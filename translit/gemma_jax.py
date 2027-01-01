"""Gemma 3 1B written in JAX, to train it on Colab's TPU. It reads and writes the usual Hugging Face weight files.

Shapes: B rows, T tokens, 4 attention heads that share one key and one value (256 numbers each).
"""
import json
import math
from functools import partial
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np

from .normalize import first_line
from .prompts import END, prompt_ids

NAMES = {"q": "self_attn.q_proj", "k": "self_attn.k_proj", "v": "self_attn.v_proj", "o": "self_attn.o_proj",
         "q_norm": "self_attn.q_norm", "k_norm": "self_attn.k_norm", "gate": "mlp.gate_proj", "up": "mlp.up_proj",
         "down": "mlp.down_proj", "before_attn": "input_layernorm", "after_attn": "post_attention_layernorm",
         "before_mlp": "pre_feedforward_layernorm", "after_mlp": "post_feedforward_layernorm"}


# Weight files

def load(folder):
    """(weights, settings). The weights of the same matrix in every layer are stacked into one array."""
    import torch
    from safetensors.torch import load_file
    config, files = json.loads(Path(folder, "config.json").read_text()), sorted(Path(folder).glob("*.safetensors"))
    raw = {k: v.to(torch.float32).numpy() for f in files for k, v in load_file(f).items()}
    layers = {short: np.stack([raw[f"model.layers.{i}.{long}.weight"] for i in range(config["num_hidden_layers"])]) for short, long in NAMES.items()}
    return {"embed": raw["model.embed_tokens.weight"], "norm": raw["model.norm.weight"], "layers": layers}, config


def save(weights, folder):
    """The same weight file that Hugging Face writes, in half precision."""
    import torch
    from safetensors.torch import save_file
    half = lambda x: torch.from_numpy(np.asarray(x, dtype=np.float32).copy()).to(torch.bfloat16)
    out = {"model.embed_tokens.weight": half(weights["embed"]), "model.norm.weight": half(weights["norm"])}
    for short, long in NAMES.items():
        for i, w in enumerate(np.asarray(weights["layers"][short])):
            out[f"model.layers.{i}.{long}.weight"] = half(w)
    save_file(out, Path(folder, "model.safetensors"), metadata={"format": "pt"})


# The model

def norm(w, x):
    wide = x.astype(jnp.float32)
    return (wide * jax.lax.rsqrt(jnp.mean(wide * wide, -1, keepdims=True) + 1e-6) * (1 + w)).astype(x.dtype)


def rotate(x, positions, base):
    """Rotary position embedding on the last axis. x: B, T, heads, 256."""
    half = x.shape[-1] // 2
    angle = positions[..., None, None] * base ** (-jnp.arange(half) / half)
    cos, sin, a, b = jnp.cos(angle), jnp.sin(angle), x[..., :half], x[..., half:]
    return jnp.concatenate([a * cos - b * sin, b * cos + a * sin], -1).astype(x.dtype)


def layer(w, x, positions, base, mask, cache, heads):
    """One block. cache: this layer's keys and values so far (B, S, 256 each), or None while training."""
    times = lambda name, y: y @ w[name].astype(y.dtype).T
    B, T, _ = x.shape
    y = norm(w["before_attn"], x)
    q = rotate(norm(w["q_norm"], times("q", y).reshape(B, T, heads, -1)), positions, base)
    k = rotate(norm(w["k_norm"], times("k", y))[:, :, None], positions, base)[:, :, 0]
    v = times("v", y)
    if cache is not None:                   # put this step's keys and values at their own places
        rows = jnp.arange(B)[:, None]
        k, v = cache[0].at[rows, positions].set(k), cache[1].at[rows, positions].set(v)
        cache = (k, v)
    score = jnp.einsum("bthd,bsd->bhts", q, k).astype(jnp.float32) / math.sqrt(q.shape[-1])
    share = jax.nn.softmax(jnp.where(mask[:, None], score, -1e30), -1).astype(x.dtype)
    y = times("o", jnp.einsum("bhts,bsd->bthd", share, v).reshape(B, T, -1))
    x = x + norm(w["after_attn"], y)
    y = norm(w["before_mlp"], x)
    y = times("down", jax.nn.gelu(times("gate", y), approximate=True) * times("up", y))
    return x + norm(w["after_mlp"], y), cache


def bases(config):
    """Every sixth layer looks far, with slower position waves. The others look near."""
    n = config["num_hidden_layers"]
    kinds = config.get("layer_types") or ["full_attention" if (i + 1) % 6 == 0 else "sliding_attention" for i in range(n)]
    return jnp.array([1e6 if k == "full_attention" else 1e4 for k in kinds], jnp.float32)


def run(weights, config, ids, positions=None, cache=None, dtype=jnp.bfloat16, keep=None):
    """The last layer's output for every token (B, T, 1152), and the cache. keep: what to store for the backward pass."""
    B, T = ids.shape
    if positions is None:
        positions = jnp.broadcast_to(jnp.arange(T), (B, T))
    size = T if cache is None else cache[0].shape[2]
    mask = jnp.arange(size)[None, None] <= positions[:, :, None]        # a token looks only at itself and to the left
    x = (weights["embed"][ids] * math.sqrt(config["hidden_size"])).astype(dtype)

    def step(x, part):
        w, base, old = part
        return layer(w, x, positions, base, mask, old, config["num_attention_heads"])

    if cache is None:
        step = jax.checkpoint(step, policy=keep, prevent_cse=False)
    x, cache = jax.lax.scan(step, x, (weights["layers"], bases(config), cache))
    return norm(weights["norm"], x), cache


# Writing answers

def new_cache(config, rows, size, dtype):
    shape = (config["num_hidden_layers"], rows, size, config["head_dim"])
    return jnp.zeros(shape, dtype), jnp.zeros(shape, dtype)


def answer(weights, config, ids, lengths, room, stops, marks, key=None, dtype=jnp.bfloat16):
    """The most likely next piece, again and again. ids: prompts padded on the right. Returns B x room token ids.

    marks: the vowel sign that each word piece starts and ends with, to never write the same one twice in a row.
    key: with a random key, every piece is drawn by its probability instead.
    """
    (first, last), (B, P) = marks, ids.shape
    head = lambda x: x.astype(jnp.float32) @ weights["embed"].T
    hidden, cache = run(weights, config, ids, cache=new_cache(config, B, P + room, dtype), dtype=dtype)

    def choose(hidden, before, t):
        end = last[before][:, None]
        scores = jnp.where((end != 0) & (first[None] == end), -jnp.inf, head(hidden))
        return jnp.argmax(scores, -1) if key is None else jax.random.categorical(jax.random.fold_in(key, t), scores)

    rows = jnp.arange(B)
    token = choose(hidden[rows, lengths - 1], ids[rows, lengths - 1], 0)
    out = jnp.zeros((B, room), jnp.int32).at[:, 0].set(token)
    done = jnp.isin(token, stops)

    def more(state):
        return (state[0] < room) & ~jnp.all(state[3])

    def write(state):
        t, token, cache, done, out = state
        hidden, cache = run(weights, config, token[:, None], (lengths + t - 1)[:, None], cache, dtype)
        token = jnp.where(done, 0, choose(hidden[:, 0], token, t))
        return t + 1, token, cache, done | jnp.isin(token, stops), out.at[:, t].set(token)

    return jax.lax.while_loop(more, write, (1, token, cache, done, out))[4]


class Writer:
    """Answers questions with the current weights, 100 at a time, with the same rules as translit/generate.py."""

    def __init__(self, config, tok, rows=100):
        from .generate import edge_marks
        self.tok, self.rows = tok, rows
        self.marks = tuple(jnp.asarray(x.numpy()[:config["vocab_size"]]) for x in edge_marks(tok))
        self.stops = jnp.array([tok.eos_token_id, tok.convert_tokens_to_ids(END)])
        self.run = jax.jit(partial(answer, config=config), static_argnames=("room",))

    def __call__(self, weights, items, key=None):
        prompts, out = [prompt_ids(self.tok, i.lang, i.direction, i.source) for i in items], [None] * len(items)
        order = sorted(range(len(items)), key=lambda i: len(prompts[i]))
        up = lambda n: 32 * math.ceil(n / 32)           # few different shapes, because each one takes time to compile
        for s in range(0, len(order), self.rows):
            idx = order[s:s + self.rows]
            some = [prompts[i] for i in idx] + [prompts[idx[0]]] * (self.rows - len(idx))
            width = up(max(map(len, some)))
            room = up(3 * max(len(self.tok(items[i].source, add_special_tokens=False)["input_ids"]) for i in idx) + 16)
            ids = np.array([p + [0] * (width - len(p)) for p in some], np.int32)
            got = self.run(weights, ids=ids, lengths=np.array([len(p) for p in some]), room=room, stops=self.stops, marks=self.marks,
                           key=None if key is None else jax.random.fold_in(key, s))
            for i, tokens in zip(idx, np.asarray(got).tolist()):
                out[i] = first_line(self.tok.decode(tokens, skip_special_tokens=True))
        return out
