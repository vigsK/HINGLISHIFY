"""Build the public model and the demo Space. Nothing is uploaded without --upload.

python huggingface/publish.py model                 (needs HF_TOKEN, about 5 GB of disk and 10 GB of memory)
python huggingface/publish.py space
python huggingface/publish.py model --upload        (creates a private repo; add --public when it is ready)
"""
import argparse
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

BASE = "google/gemma-3-1b-it"
CKPT = "vigsK/gemma-3-1b-hindi-translit-checkpoints"            # private: the exact files that were scored
ADAPTER = "0b874805d82aaea3c667f9f5916f98a4405970bb"
COUNTS = "6a48a27a0764bde84ca524a2e41b12fb322b92ba"
ADAPTER_SHA256 = "9a1bcc22a83fb0e79ed8aeddb362e6665e97db5bb3f6c9f150dfb8a9d38910d9"
TERMS = "https://gemma.ai/resources/terms/"
NOTICE = "Gemma is provided under and subject to the Gemma Terms of Use found at gemma.ai/resources/terms\n"
REPOS = {"model": "vigsK/hinglishify-gemma-3-1b", "space": "vigsK/hinglishify"}


def download_final():
    """The adapter that was scored, checked by its fingerprint, and its word counts."""
    from huggingface_hub import hf_hub_download
    adapter = Path(hf_hub_download(CKPT, "C/best/adapter_model.safetensors", revision=ADAPTER))
    hf_hub_download(CKPT, "C/best/adapter_config.json", revision=ADAPTER)
    assert hashlib.sha256(adapter.read_bytes()).hexdigest() == ADAPTER_SHA256, "this is not the final model"
    return adapter.parent, Path(hf_hub_download(CKPT, "rerank/word_counts.json", revision=COUNTS))


def merge(base, adapter, out):
    """The adapter added into Gemma, in the same 32-bit numbers that were scored."""
    from translit.generate import load_model
    model, tok = load_model(base, str(adapter))
    model.save_pretrained(out)
    tok.save_pretrained(out)


def read_terms():
    """Gemma's licence asks for a copy of the terms next to the model."""
    with urllib.request.urlopen(TERMS, timeout=30) as page:
        text = page.read()
    assert b"Gemma Terms of Use" in text, "the terms page looks wrong"
    return text


def check(out):
    """The saved model must give the answers that were scored on the chat messages."""
    from chat import load_messages, hindi_view
    from transliterate import Transliterator
    rows = load_messages(ROOT / "chat_messages/roman_to_hindi.csv", "hindi", hindi_view)
    lines = (ROOT / "results/chat/roman_to_hindi.jsonl").read_text(encoding="utf-8").splitlines()
    saved = {x["id"]: x["raw"].strip() for x in map(json.loads, lines)}
    model = Transliterator(str(out), counts=json.loads((out / "word_counts.json").read_text(encoding="utf-8")))
    same = 0
    for r in rows:
        got = model(r["clean"])
        same += got == saved[f"{r['id']}-clean"]
    print(f"same answer as the scored model: {same} of {len(rows)} messages (a GPU and a CPU can differ on one or two)")
    print("ghumti →", model("ghumti"), "(should be घूमती)")
    return same


def build_model(out):
    terms, (adapter, counts) = read_terms(), download_final()
    merge(BASE, adapter, out)
    shutil.copy(counts, out / "word_counts.json")
    if check(out) < 28:
        raise SystemExit("the saved model does not match the scored one, so do not upload it")
    (out / "NOTICE").write_text(NOTICE, encoding="utf-8")
    (out / "GEMMA_TERMS.html").write_bytes(terms)       # written last: it marks a finished build


def build_space(out):
    """The app, and the answering code it shares with the scoring."""
    shutil.copytree(HERE / "space", out, dirs_exist_ok=True)
    shutil.copy(ROOT / "transliterate.py", out)
    shutil.copytree(ROOT / "translit", out / "translit", ignore=shutil.ignore_patterns("__pycache__"))


def upload(kind, out, public):
    from huggingface_hub import HfApi
    api, repo = HfApi(), REPOS[kind]
    extra = {"space_sdk": "gradio", "space_hardware": "zero-a10g"} if kind == "space" else {}
    api.create_repo(repo, repo_type=kind, private=True, exist_ok=True, **extra)
    api.upload_folder(repo_id=repo, repo_type=kind, folder_path=str(out))
    if public:
        api.update_repo_settings(repo, repo_type=kind, private=False)
    print("uploaded", repo, "(public)" if public else "(private unless it was already public)")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=["model", "space"])
    p.add_argument("--upload", action="store_true")
    p.add_argument("--public", action="store_true", help="with --upload: let everyone open it")
    a = p.parse_args(argv)
    out = ROOT / "outputs" / f"hf-{a.kind}"
    if a.kind == "space" or not (out / "GEMMA_TERMS.html").exists():        # a finished model is not built twice
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        {"model": build_model, "space": build_space}[a.kind](out)
    if a.kind == "model":
        shutil.copy(HERE / "model_card.md", out / "README.md")
    print("ready:", out)
    if a.upload:
        upload(a.kind, out, a.public)


if __name__ == "__main__":
    main()
