"""Load a model and generate answers: one greedy answer each, or the top few."""
import unicodedata
from functools import lru_cache

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, LogitsProcessor, LogitsProcessorList

from .prompts import END, prompt_ids


def load_model(name, adapter=None):
    """Gemma, with the LoRA adapter merged in if one is given. Returns (model, tokenizer)."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # eager: on Kaggle's T4, the default attention gave wrong answers for some batches
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="eager").to(device)
    if adapter:
        model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
    return model, AutoTokenizer.from_pretrained(name)


@lru_cache(maxsize=1)
def edge_marks(tok):
    """For every piece of the tokenizer: the vowel sign or dot it starts with, and the one it ends with (0: none)."""
    pieces = tok.convert_ids_to_tokens(list(range(len(tok))))
    mark = lambda c: ord(c) if unicodedata.category(c) in ("Mn", "Mc") else 0
    return torch.tensor([mark(p[0]) if p else 0 for p in pieces]), torch.tensor([mark(p[-1]) if p else 0 for p in pieces])


class NoRepeatedMarks(LogitsProcessor):
    """Never write the same vowel sign or dot twice in a row. An earlier run got stuck and wrote one 424 times.

    Hindi never needs it, so a normal answer stays the same.
    """

    def __init__(self, tok, device="cpu"):
        self.first, self.last = (x.to(device) for x in edge_marks(tok))

    def __call__(self, input_ids, scores):
        last = self.last[input_ids[:, -1]].unsqueeze(1)
        banned = (last != 0) & (self.first == last)
        n = min(banned.shape[1], scores.shape[1])       # Gemma's tokenizer has one piece more than the model scores
        scores = scores.clone()
        scores[:, :n] = scores[:, :n].masked_fill(banned[:, :n], float("-inf"))
        return scores


@torch.no_grad()
def generate(model, tok, items, batch_size=32, make_prompt=prompt_ids, beams=1):
    """items need .lang, .direction, .source. Returns raw answers in the same order.
    With beams > 1, each answer is a list of that many (raw answer, log probability), the best first.
    """
    prompts = [make_prompt(tok, i.lang, i.direction, i.source) for i in items]
    order = sorted(range(len(items)), key=lambda i: len(prompts[i]))  # similar lengths together
    out = [None] * len(items)
    stop = [tok.eos_token_id, tok.convert_tokens_to_ids(END)]
    rules = LogitsProcessorList([NoRepeatedMarks(tok, model.device)])
    model.eval()
    for start in range(0, len(order), batch_size):
        idx = order[start:start + batch_size]
        width = max(len(prompts[i]) for i in idx)
        # Pad on the left, so every prompt ends where generation begins.
        ids = torch.tensor([[tok.pad_token_id] * (width - len(prompts[i])) + prompts[i] for i in idx])
        mask = torch.tensor([[0] * (width - len(prompts[i])) + [1] * len(prompts[i]) for i in idx])
        longest = max(len(tok(items[i].source, add_special_tokens=False)["input_ids"]) for i in idx)
        got = model.generate(input_ids=ids.to(model.device), attention_mask=mask.to(model.device),
                             do_sample=False, top_k=None, top_p=None, max_new_tokens=3 * longest + 16,
                             eos_token_id=stop, pad_token_id=tok.pad_token_id, logits_processor=rules,
                             num_beams=beams, num_return_sequences=beams, length_penalty=0.0,      # 0: do not favour long answers
                             return_dict_in_generate=True, output_scores=beams > 1)
        texts = tok.batch_decode(got.sequences[:, width:], skip_special_tokens=True)
        for n, i in enumerate(idx):
            if beams == 1:
                out[i] = texts[n]
            else:
                mine = slice(n * beams, (n + 1) * beams)
                out[i] = list(zip(texts[mine], got.sequences_scores[mine].tolist()))
    return out
