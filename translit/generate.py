"""Greedy batched generation."""
import torch

from .prompts import END, prompt_ids


def first_line(raw):
    """The only output cleaning, used for every model."""
    return next((x.strip() for x in raw.splitlines() if x.strip()), "")


@torch.no_grad()
def generate(model, tok, items, batch_size=32):
    """items need .lang, .direction, .source. Returns raw answers in the same order."""
    prompts = [prompt_ids(tok, i.lang, i.direction, i.source) for i in items]
    order = sorted(range(len(items)), key=lambda i: len(prompts[i]))  # similar lengths together
    out = [None] * len(items)
    stop = [tok.eos_token_id, tok.convert_tokens_to_ids(END)]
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
                             eos_token_id=stop, pad_token_id=tok.pad_token_id)
        for i, text in zip(idx, tok.batch_decode(got[:, width:], skip_special_tokens=True)):
            out[i] = text
    return out
