import gzip
import os
import shutil

import pytest


@pytest.fixture(scope="session")
def tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(os.environ.get("TOKENIZER", "google/gemma-3-1b-it"))


@pytest.fixture(scope="session")
def tiny(tmp_path_factory, tok):
    """The folder of a tiny random Gemma, so the real scripts can run without a GPU."""
    import torch
    from transformers import Gemma3ForCausalLM, Gemma3TextConfig
    path = tmp_path_factory.mktemp("tiny")
    assert len(tok) == 262145       # as in the real Gemma 3 1B: the tokenizer has one piece more than the model scores
    torch.manual_seed(0)
    Gemma3ForCausalLM(Gemma3TextConfig(
        vocab_size=262144, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=2,
        num_key_value_heads=1, head_dim=16, query_pre_attn_scalar=16, pad_token_id=tok.pad_token_id)).save_pretrained(path)
    tok.save_pretrained(path)
    return str(path)


@pytest.fixture(scope="session")
def root(tmp_path_factory):
    """The real word lists and sentences, plus a small made-up Wikipedia file."""
    from translit.data import held_out, test_items
    root = tmp_path_factory.mktemp("data")
    for name in ("lexicons", "romanized"):
        shutil.copytree(f"data/hi/{name}", root / "hi" / name)
    test = next(i.native for i in test_items("data", "hi") if i.kind == "sent" and len(i.native.split()) > 6)
    test_word = sorted(held_out("data", "hi")[0])[0]
    new = "यह खटपटाहटी बहुत नया शब्द है।"
    lines = [new, new, "वह खटपटाहटी से डर रहा था।", test, f"यह खटपटाहटी {test_word} के साथ है।", "यह खटपटाहटी English वाला है।",
             "खटपटाहटी है", "यह एकबारटाइपो वाला वाक्य है।"]
    folder = root / "hi" / "native_script_wikipedia"
    folder.mkdir()
    with gzip.open(folder / "hi.wiki-filt.train.text.shuf.txt.gz", "wt", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return root
