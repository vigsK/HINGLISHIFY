"""Build the public page of Hinglishify-Gemma-3-1B-Extended and the demo. Nothing is uploaded without --upload.

python huggingface/publish.py model                 (needs HF_TOKEN, Dakshina, see the README and a GPU, or 10 GB of memory)
python huggingface/publish.py space                 (needs nothing)
python huggingface/publish.py model --upload        (a private page; add --public when it is ready)
python huggingface/publish.py space --upload --public       (changes the live demo; if it does not start, the old one is put back)
"""
import argparse
import hashlib
import json
import shutil
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

CKPT = "vigsK/gemma-3-1b-hindi-translit-checkpoints"            # private: the exact files that were scored
MODEL = "c671566ee61edb244bcd28e583d66870d624fe05"              # step 6,606
MODEL_SHA256 = "57f608bdfe085ced44fddf71365aad55ff6fb28544abc559aba384e3840458f8"
COUNTS = "bc577fa6321ec84e9f6f9637fabeb59061f754d4"             # the word counts that were scored with it
TERMS = "https://gemma.ai/resources/terms/"
NOTICE = "Gemma is provided under and subject to the Gemma Terms of Use found at gemma.ai/resources/terms\n"
OLDER = ["vigsK/hinglishify-gemma-3-1b", "vigsK/hinglishify-gemma-3-1b-chat"]     # the earlier models
FINAL = "vigsK/hinglishify-gemma-3-1b-lora"
REPOS = {"model": "vigsK/hinglishify-gemma-3-1b-extended", "space": "kv590/hinglishify"}


def download_final(out):
    """The model's files, checked by their fingerprint, and the three files of the helpers."""
    from huggingface_hub import snapshot_download
    from translit.combine import FILES, make_files
    best = Path(snapshot_download(CKPT, revision=MODEL, allow_patterns="G/best/*"), "G/best")
    with open(best / "model.safetensors", "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == MODEL_SHA256, "this is not the published model"
    for file in best.iterdir():
        if file.name != "state.json":                   # only used to continue a training
            shutil.copy(file, out)
    saved, data = Path(snapshot_download(CKPT, revision=COUNTS, allow_patterns=["G/lm/word_groups.npz", "rerank/word_counts.json"])), ROOT / "data/hi"
    shutil.copy(saved / "G/lm/word_groups.npz", data)
    shutil.copy(saved / "rerank/word_counts.json", data)
    make_files(ROOT / "data", "hi")                     # only the people's spellings are still missing
    for name in FILES:
        shutil.copy(data / name, out)


def read_terms():
    """Gemma's licence asks for a copy of the terms next to the model."""
    with urllib.request.urlopen(TERMS, timeout=30) as page:
        text = page.read()
    assert b"Gemma Terms of Use" in text, "the terms page looks wrong"
    return text


def check(out):
    """The built model must give the saved answers to the chat messages."""
    from chat import hindi_view, load_messages
    from transliterate import load_final
    rows = load_messages(ROOT / "chat_messages/roman_to_hindi.csv", "hindi", hindi_view)
    lines = (ROOT / "results/hinglishify-gemma-3-1b-extended/chat/roman_to_hindi.jsonl").read_text(encoding="utf-8").splitlines()
    saved, model = {x["id"]: x["raw"] for x in map(json.loads, lines)}, load_final(str(out))
    same = sum(model(r[version]) == saved[f"{r['id']}-{version}"] for r in rows for version in ("typed", "clean"))
    print(f"same answer as saved: {same} of {2 * len(rows)} (two kinds of GPU can differ on a few)", flush=True)
    return same / (2 * len(rows))


def build_model(out):
    terms = read_terms()
    download_final(out)
    if check(out) < 0.9:
        raise SystemExit("the built model does not match the saved answers, so do not upload it")
    (out / "NOTICE").write_text(NOTICE, encoding="utf-8")
    (out / "GEMMA_TERMS.html").write_bytes(terms)       # written last: it marks a finished build


def build_space(out):
    """The app, and the answering code it shares with the scoring."""
    shutil.copytree(HERE / "space", out, dirs_exist_ok=True)
    shutil.copy(ROOT / "transliterate.py", out)
    shutil.copytree(ROOT / "translit", out / "translit", ignore=shutil.ignore_patterns("__pycache__"))


def wait_for_demo(api, repo, minutes=25):
    """Wait until the demo runs the newest upload. Returns its last state."""
    newest = api.space_info(repo).sha
    for _ in range(minutes * 4):
        time.sleep(15)
        now = api.get_space_runtime(repo)
        if now.stage.endswith("ERROR") or (now.stage == "RUNNING" and now.raw.get("sha", newest) == newest):
            break
    print("demo:", now.stage, flush=True)
    return now.stage


def with_note(card):
    """An older model's page, with a line under its title that links to the final model."""
    note = f"> **The final model is now [Hinglishify-Gemma-3-1B-LoRA](https://huggingface.co/{FINAL}).** This page is about an earlier run.\n\n"
    title = card.index("\n# ") + 1
    after = card.index("\n", title) + 2
    return card if note in card else card[:after] + note + card[after:]


def upload(kind, out, public):
    from huggingface_hub import HfApi, snapshot_download
    api, repo = HfApi(), REPOS[kind]
    if kind == "model":
        api.create_repo(repo, private=True, exist_ok=True)
        api.upload_folder(repo_id=repo, folder_path=str(out))
        if public:
            api.update_repo_settings(repo, private=False)
            for name in OLDER:
                card = Path(api.hf_hub_download(name, "README.md")).read_text(encoding="utf-8")
                if with_note(card) != card:
                    api.upload_file(repo_id=name, path_in_repo="README.md", path_or_fileobj=with_note(card).encode(), commit_message="Link to the final model")
        print("uploaded", repo, "(public)" if public else "(private unless it was already public)")
        return
    if not public:
        raise SystemExit("the demo is live, so changing it needs --public too")
    from huggingface_hub import model_info
    assert not model_info(REPOS["model"], token=False).private, "make the model public first: the demo downloads it"
    old = snapshot_download(repo, repo_type="space", revision=api.space_info(repo).sha, local_dir=ROOT / "outputs/hf-space-before")
    api.upload_folder(repo_id=repo, repo_type="space", folder_path=str(out), commit_message="Update the demo")
    state = wait_for_demo(api, repo)
    if state.endswith("ERROR"):
        api.upload_folder(repo_id=repo, repo_type="space", folder_path=str(old), ignore_patterns=".cache/**", commit_message="Go back to the version before")
        wait_for_demo(api, repo)
        raise SystemExit("the new demo did not start, so the old version is back. See the Space's logs")
    print("the new demo is live:" if state == "RUNNING" else "the new demo is still starting, look again in a few minutes:", repo)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["model", "space"])
    p.add_argument("--upload", action="store_true")
    p.add_argument("--public", action="store_true", help="with --upload: let everyone see it")
    a = p.parse_args(argv)
    out = ROOT / "outputs" / f"hf-{a.kind}"
    if a.kind == "space" or not (out / "GEMMA_TERMS.html").exists():        # a finished model is not built twice
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        {"model": build_model, "space": build_space}[a.kind](out)
    if a.kind == "model":
        shutil.copy(HERE / "model_card.md", out / "README.md")
        shutil.copy(HERE / "extended-architecture.png", out)       # the diagram on the page
    print("ready:", out)
    if a.upload:
        upload(a.kind, out, a.public)


if __name__ == "__main__":
    main()
