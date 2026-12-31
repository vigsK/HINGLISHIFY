"""Make notebooks/train_run_f.ipynb. The notebook downloads the project's code from the private Hugging Face repo.

python notebooks/build_run_f.py                 (makes the notebook. Run it again after any code change)
python notebooks/build_run_f.py --upload        (also uploads the code. Needs HF_TOKEN)
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["train.py", "evaluate.py", "chat.py", "get_data.py", *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "translit").glob("*.py")),
         "data/hi/generated/pairs.tsv", "chat_messages/hindi_to_roman.csv", "chat_messages/roman_to_hindi.csv", "chat_messages/new_slang/roman_to_hindi.csv"]

INTRO = """# HINGLISHIFY: training run F

Run F trains from the **original Gemma** with the choices that worked best so far, and with more chat spellings.

| Part | Choice |
|---|---|
| Kept from run C | All its data, LoRA and learning rate settings, both fixes when answering |
| Kept from run E | A shortened copy of every Roman → Hindi sentence, drawn again on each pass. The best model is chosen on five groups, including shortened sentences |
| **New** | Everyday Wikipedia sentences with words such as तुम, कल and क्या, in normal and short spelling. Each Roman word is a spelling that people wrote in Dakshina |
| Length | 3 passes, the same total as run C plus run E |

**How to run**
1. Choose the **A100** GPU.
2. Add your Hugging Face token as a secret called **HF_TOKEN**. It needs write access, and access to Gemma. Without a secret, the notebook asks for it in a hidden box.
3. Choose **Run all**. If the session stops, choose **Run all** again: training continues from the last upload.

**Numbers to beat** in the training log (`mean_cer`, lower is better): run C **11.55**, run E **11.05**.

**How run F is judged, fixed before the run**
- It should beat run E on shortened validation sentences and on fresh chat messages.
- It should not be clearly worse than run C on the four normal validation groups.
- The test set is not used. Run C stays the final model until you decide otherwise.
"""

CONFIG = '''RUN = "F"               # recipe name, and the upload folder on Hugging Face
# The exact uploads of run C's and run E's best models, for the comparison
MODELS = {"C": ("0b874805d82aaea3c667f9f5916f98a4405970bb", "9a1bcc22a83fb0e79ed8aeddb362e6665e97db5bb3f6c9f150dfb8a9d38910d9"),
          "E": ("ce6791be504957db25fc8f1291ecb208843f3fce", "9228c1c35ff2b20b62ee2a29cd23f0977a41adfa37204ffec19966236a4288a4")}
COUNTS = "6a48a27a0764bde84ca524a2e41b12fb322b92ba"        # the Hindi word counts of the final model
CODE = "code-F"         # the folder with the project's code on Hugging Face
CODE_SHA256 = "@@SHA@@"
CODE_FILES = @@FILES@@'''

INSTALL = '''!nvidia-smi --query-gpu=name,memory.total --format=csv
!pip install -q transformers==5.27.1 peft==0.22.0'''

SETUP = '''import hashlib, json, os, subprocess, sys
from pathlib import Path
import torch
from huggingface_hub import HfApi, snapshot_download

assert torch.cuda.is_available(), "Choose a GPU first"
MEMORY = torch.cuda.get_device_properties(0).total_memory / 1e9
MICRO = 4096 if MEMORY > 35 else 1024       # tokens on the GPU at once. This changes the speed, not the training batch
print(f"{torch.cuda.get_device_name(0)}, {MEMORY:.0f} GB: pieces of {MICRO} tokens")
if "A100" not in torch.cuda.get_device_name(0):
    print("WARNING: this is not an A100, so the run will take longer")


def hf_token():
    """From the environment, Colab or Kaggle secrets, or a hidden box. Never printed."""
    if os.environ.get("HF_TOKEN"):
        return os.environ["HF_TOKEN"]
    try:
        from google.colab import userdata
        return userdata.get("HF_TOKEN")
    except Exception:
        pass
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        from getpass import getpass
        return getpass("Hugging Face token: ")


os.environ["HF_TOKEN"] = hf_token()
os.environ["TOKENIZERS_PARALLELISM"] = "false"
api = HfApi()
api.auth_check("google/gemma-3-1b-it")                  # fails if Gemma access is not granted
CKPT = f"{api.whoami()['name']}/gemma-3-1b-hindi-translit-checkpoints"
api.create_repo(CKPT, private=True, exist_ok=True)      # fails if the token cannot write
print("Hugging Face access is ready")


def run(script, *args):
    """Run a script, show its output as it comes, and stop the notebook if it fails."""
    with subprocess.Popen([sys.executable, *script.split(), *map(str, args)], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as p:
        for line in p.stdout:
            print(line, end="", flush=True)
    if p.returncode:
        raise RuntimeError(f"{script} failed: see the output above")'''

CODE = '''# The project's code, run C's generated pairs and the chat messages, from the private Hugging Face repo
if Path.cwd().name != CODE:
    snapshot_download(CKPT, allow_patterns=f"{CODE}/*", local_dir=".")
    os.chdir(CODE)
found = hashlib.sha256()
for name in CODE_FILES:
    found.update(name.encode() + Path(name).read_bytes())
assert found.hexdigest() == CODE_SHA256, "this is not the code that was tested for this notebook"
print(len(CODE_FILES), "files are ready")'''

DATA = '''# Dakshina (a 2 GB stream, only the Hindi files are saved), then the everyday sentences (a few minutes, no GPU)
if not Path("data/hi/native_script_wikipedia").exists():
    run("get_data.py")
if not Path("data/hi/generated/everyday.txt").exists():
    run("-m translit.everyday")
everyday = Path("data/hi/generated/everyday.txt").read_text(encoding="utf-8").splitlines()
assert len(everyday) >= 5000, f"only {len(everyday)} everyday sentences: too few for run F. Stop here and ask"
api.upload_file(repo_id=CKPT, path_or_fileobj="data/hi/generated/everyday.txt", path_in_repo=f"data-{RUN}/everyday.txt")

for name, (revision, sha) in MODELS.items():
    snapshot_download(CKPT, revision=revision, allow_patterns=f"{name}/best/adapter*", local_dir="outputs")
    found = hashlib.sha256(Path(f"outputs/{name}/best/adapter_model.safetensors").read_bytes()).hexdigest()
    assert found == sha, f"this is not run {name}'s best model"
snapshot_download(CKPT, revision=COUNTS, allow_patterns="rerank/word_counts.json", local_dir="outputs")
print("Data, run C and run E are ready")'''

LOOK = '''# Read these before training: the new rows, as the model will see them, and how often it sees some short forms
sys.path.insert(0, ".")
import random
from collections import Counter
from translit.everyday import human_spellings, romanise
from translit.normalize import score_view
from translit.recipes import RECIPES
from translit.shorten import MORE, shorten

rng, spellings = random.Random(1), human_spellings("data", "hi")
for text in rng.sample(everyday, 20):
    roman, hindi = romanise(text, spellings, rng)
    print(f"{shorten(roman, hindi, rng, MORE)}   |   {roman}   →   {hindi}")

print(f"\\n{'short form':<14}{'run E':>8}{'run F':>8}   (examples in one pass)")
pairs = {}
for name in "EF":
    pairs[name] = Counter()
    for r in RECIPES[name]("data", "hi", 13, 0):
        a, b = score_view(r.source, "roman", "main").split(), score_view(r.target, "native", "main").split()
        if r.direction == "r2n" and len(a) == len(b):
            pairs[name].update(zip(a, b))
for pair in [("h", "है"), ("kl", "कल"), ("tm", "तुम"), ("hu", "हूं"), ("kr", "कर"), ("rhe", "रहे"), ("nhi", "नहीं"), ("kch", "कुछ"), ("kha", "कहाँ"), ("thik", "ठीक"), ("jldi", "जल्दी")]:
    print(f"{' = '.join(pair):<14}{pairs['E'][pair]:>8}{pairs['F'][pair]:>8}")'''

TRAIN = '''# Training: 3 passes from the original Gemma. It scores and uploads every quarter pass, and continues by itself after a break.
resume = f"{RUN}/last/state.pt" in api.list_repo_files(CKPT)
finished = False
if resume:
    snapshot_download(CKPT, allow_patterns=f"{RUN}/*", local_dir="outputs")
    state = torch.load(f"outputs/{RUN}/last/state.pt", map_location="cpu")
    finished = state["step"] >= state["max_steps"] or state["bad"] >= 4      # 4 checks without a new best end the run
    print(f"found an upload at step {state['step']} of {state['max_steps']}")
if finished:
    print("Training is already finished")
else:
    run("train.py", "--recipe", "F", "--passes", 3, "--micro-tokens", MICRO, "--out", f"outputs/{RUN}", "--hub-repo", CKPT,
        *(["--resume"] if resume else []))'''

SCORE = '''# Runs C, E and F answer the same questions on the same GPU. Answers that are already saved are not made again.
OUT, CHAT = Path("results/validation"), Path("results/chat")
ADAPTERS = {"C": "outputs/C/best", "E": "outputs/E/best", "F": f"outputs/{RUN}/best"}
for name, adapter in ADAPTERS.items():
    model = ["--name", f"run-{name.lower()}", "--adapter", adapter, "--out", OUT]
    for file, job in ((f"val-run-{name.lower()}.jsonl", ["predict"]), (f"short-run-{name.lower()}.jsonl", ["predict", "--split", "short"]),
                      (f"candidates/val-run-{name.lower()}.jsonl", ["candidates"])):
        if not (OUT / file).exists():
            run("evaluate.py", *job, *model)
    run("evaluate.py", "rerank", "--name", f"run-{name.lower()}", "--out", OUT, "--counts", "outputs/rerank/word_counts.json")
run("evaluate.py", "report", "--out", OUT, "--compare", "run-f-final", "run-c-final", "--compare", "run-f-final", "run-e-final")
run("evaluate.py", "report", "--out", OUT, "--split", "short", "--compare", "run-f", "run-c", "--compare", "run-f", "run-e")

import chat


def test_messages(folder, label):
    """Every model on one set of messages. Returns a table."""
    rows = chat.load_messages(Path(folder, "roman_to_hindi.csv"), "hindi", chat.hindi_view)
    lines = [f"\\n## {label}\\n", "| Model | Typed, fully right | Typed, WER | Typed, shortened words right | Clean spelling, WER |", "|---|---|---|---|---|"]
    for name, adapter in ADAPTERS.items():
        out = CHAT / Path(folder).name / name
        if not (out / "roman_to_hindi.jsonl").exists():
            run("chat.py", "predict", "--messages", folder, "--adapter", adapter, "--out", out)
        saved = {r["id"]: chat.first_line(r["raw"]) for r in map(json.loads, (out / "roman_to_hindi.jsonl").read_text(encoding="utf-8").splitlines())}
        typed, clean = ([chat.score_hindi(r, saved[f"{r['id']}-{v}"]) for r in rows] for v in ("typed", "clean"))
        words = [chat.word_groups(r, saved[f"{r['id']}-typed"])["shortened"] for r in rows]
        lines.append(chat.table_row(f"Run {name}", f"{sum(s['exact'] for s in typed)} of {len(rows)}", f"{chat.summarise(typed)['wer']:.1f}",
                                    f"{sum(a for a, _ in words)} of {sum(b for _, b in words)}", f"{chat.summarise(clean)['wer']:.1f}"))
    return "\\n".join(lines) + "\\n"


tables = test_messages("chat_messages", "The first 30 chat messages") + test_messages("chat_messages/new_slang", "50 messages with slang and very short ones")
tables += "\\nThese 80 messages were read while planning run F, so they flatter it. The fresh messages below are the fair test.\\n"
(CHAT / "summary.md").write_text(tables, encoding="utf-8")
api.upload_folder(repo_id=CKPT, folder_path="results", path_in_repo=f"eval/{RUN}-val")
print(tables)'''

FRESH_INTRO = """## The fair test: fresh messages

Write about 40 chat messages **before** you look at run F's results, best from real chats without names or private details. One per line:

`typed | clean spelling | correct Hindi`

Use the same number of words in all three parts, or the message is left out of the count of shortened words. If a Hindi word has another right spelling, add it as a fourth part: `हूँ = हूं`."""

FRESH = '''FRESH = """
"""
lines = [[x.strip() for x in line.split("|")] for line in FRESH.splitlines() if line.strip()]
if not lines:
    print("No fresh messages yet. Paste them above and run this cell again")
else:
    import csv
    assert all(len(x) in (3, 4) for x in lines), "every line needs: typed | clean | Hindi"
    folder = Path("chat_messages", "fresh-" + hashlib.sha256(FRESH.encode()).hexdigest()[:8])      # changed messages get new answers
    folder.mkdir(exist_ok=True)
    with open(folder / "roman_to_hindi.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "type", "typed", "clean", "hindi", "also_accept"])
        w.writerows([n, "fresh", *x[:3], x[3] if len(x) == 4 else ""] for n, x in enumerate(lines, 1))
    table = test_messages(folder, f"{len(lines)} fresh messages")
    (CHAT / "fresh.md").write_text(table, encoding="utf-8")
    api.upload_folder(repo_id=CKPT, folder_path="results", path_in_repo=f"eval/{RUN}-val")
    print(table)'''


def fingerprint():
    found = hashlib.sha256()
    for name in FILES:
        found.update(name.encode() + (ROOT / name).read_bytes())
    return found.hexdigest()


def upload():
    """The code as one commit in the private repo."""
    from huggingface_hub import CommitOperationAdd, HfApi
    api = HfApi()
    repo = f"{api.whoami()['name']}/gemma-3-1b-hindi-translit-checkpoints"
    assert api.repo_info(repo).private, "the repo is public"
    files = [CommitOperationAdd(path_in_repo=f"code-F/{name}", path_or_fileobj=str(ROOT / name)) for name in FILES]
    print("uploaded to", api.create_commit(repo, files, commit_message="Code for training run F").commit_url)


def main(path=ROOT / "notebooks/train_run_f.ipynb"):
    cells = [("markdown", INTRO), ("code", CONFIG.replace("@@SHA@@", fingerprint()).replace("@@FILES@@", json.dumps(FILES))), ("code", INSTALL), ("code", SETUP), ("code", CODE),
             ("code", DATA), ("code", LOOK), ("code", TRAIN), ("code", SCORE), ("markdown", FRESH_INTRO), ("code", FRESH)]
    made = [{"id": f"cell-{n}", "cell_type": kind, "metadata": {}, "source": text, **({"outputs": [], "execution_count": None} if kind == "code" else {})}
            for n, (kind, text) in enumerate(cells)]
    meta = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
            "accelerator": "GPU", "colab": {"gpuType": "A100"}}
    Path(path).write_text(json.dumps({"cells": made, "metadata": meta, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False), encoding="utf-8")
    print(f"{path}: {len(FILES)} files expected on Hugging Face")


if __name__ == "__main__":
    main()
    if "--upload" in sys.argv:
        upload()
