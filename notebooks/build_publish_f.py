"""Make notebooks/publish_run_f.ipynb, which puts run F on Hugging Face: a model page, and a choice in the demo.

python notebooks/build_publish_f.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INTRO = """# HINGLISHIFY: put run F in the demo

| Account | What happens there | Colab secret |
|---|---|---|
| `vigsK` | A new model page, `vigsK/hinglishify-gemma-3-1b-chat-v2` | **HF_TOKEN** |
| `kv590` | The Gradio demo, `kv590/hinglishify`, gets run F as a fourth choice | **HF_PUBLISH_TOKEN** |

Run C stays the final model and the default choice in the demo.

**How to run**
1. Choose a GPU (a T4 is enough), and give this notebook access to both secrets.
2. Keep `PUBLIC = False` and choose **Run all**. It uploads the model as **private**, and only shows what would change in the demo.
3. Read the answers it prints, and the model page. If you are happy, set `PUBLIC = True` and choose **Run all** again. **This makes the model public and changes the live demo.** If the demo does not start again, the old version is put back."""

CONFIG = '''PUBLIC = False          # True: everyone can see the model, and the live demo gets run F

CKPT = "vigsK/gemma-3-1b-hindi-translit-checkpoints"        # private
MODEL = ("8050ce470a8aeab9f05cd653dd35a15f568d3df7", "1f286e5339cc803a823957df99f45ed9fe8d728690a5ae2529ca964779613cd8")    # run F, step 4,347
CHAT_MODEL = "vigsK/hinglishify-gemma-3-1b-chat"            # run E's page: has Gemma's licence files and the word counts
NEW_MODEL = "vigsK/hinglishify-gemma-3-1b-chat-v2"
SPACE = "kv590/hinglishify"'''

INSTALL = '''!nvidia-smi --query-gpu=name,memory.total --format=csv
!pip install -q transformers==5.27.1 peft==0.22.0'''

SETUP = '''import csv, difflib, gc, hashlib, json, os, shutil, sys, time
from pathlib import Path
import torch
from huggingface_hub import HfApi, snapshot_download

assert torch.cuda.is_available(), "Choose a GPU first"


def secret(name):
    """From the environment or Colab secrets. Never printed."""
    if os.environ.get(name):
        return os.environ[name]
    from google.colab import userdata
    return userdata.get(name)


models_token, demo_token = secret("HF_TOKEN"), secret("HF_PUBLISH_TOKEN")
os.environ["HF_TOKEN"] = models_token           # used for every download
api, demo_api = HfApi(token=models_token), HfApi(token=demo_token)
for name, a, owner in (("HF_TOKEN", api, "vigsK"), ("HF_PUBLISH_TOKEN", demo_api, "kv590")):
    assert a.whoami()["name"] == owner, f"{name} must be the token of {owner}"
api.auth_check("google/gemma-3-1b-it")          # fails if Gemma access is not granted
print("Both accounts are ready")'''

FILES = '''# The live demo's own files (its answering code is used below), run F's adapter, and the licence files
snapshot_download(SPACE, repo_type="space", local_dir="demo", token=demo_token)
snapshot_download(CKPT, revision=MODEL[0], allow_patterns="F/best/adapter*", local_dir="saved")
snapshot_download(CKPT, allow_patterns="code-F/chat_messages/*", local_dir="saved")
snapshot_download(CHAT_MODEL, allow_patterns=["NOTICE", "GEMMA_TERMS.html", "word_counts.json"], local_dir="licence")
ADAPTER, OUT = Path("saved/F/best"), Path("model-F")
found = hashlib.sha256((ADAPTER / "adapter_model.safetensors").read_bytes()).hexdigest()
assert found == MODEL[1], "this is not run F's best model"
print("Files are ready")'''

BUILD = '''# Merge the adapter into Gemma, save the result, and check that the saved model still gives the same answers
sys.path.insert(0, "demo")
from translit.generate import load_model
from transliterate import Transliterator

counts = json.loads(Path("licence/word_counts.json").read_text(encoding="utf-8"))
messages = []
for file in ("roman_to_hindi.csv", "new_slang/roman_to_hindi.csv"):
    with open(Path("saved/code-F/chat_messages", file), encoding="utf-8-sig", newline="") as f:
        messages += [row["typed"] for row in csv.DictReader(f)]

scored = Transliterator("google/gemma-3-1b-it", str(ADAPTER), counts)
expected = [scored(m) for m in messages]
(OUT / "lora").mkdir(parents=True, exist_ok=True)
scored.model.save_pretrained(OUT)
scored.tok.save_pretrained(OUT)
del scored
gc.collect()
torch.cuda.empty_cache()

public = Transliterator(str(OUT), counts=counts)
same = sum(public(m) == x for m, x in zip(messages, expected))
print(f"the saved model gives the same answer on {same} of {len(messages)} messages")
assert same == len(messages), "the saved model differs from the scored one, so it is not uploaded"

for name in ("adapter_config.json", "adapter_model.safetensors"):
    shutil.copy(ADAPTER / name, OUT / "lora")
for name in ("NOTICE", "GEMMA_TERMS.html", "word_counts.json"):
    shutil.copy(Path("licence", name), OUT)

# Run F's answers to the demo's example messages, so choosing one there needs no GPU
examples = json.loads(Path("demo/examples.json").read_text(encoding="utf-8"))
for group in examples.values():
    for message, answers in group.items():
        answers["chat_v2"] = public(" ".join(message.split()))
        print(f"{message}\\n    run C: {answers['final']}\\n    run E: {answers['chat']}\\n    run F: {answers['chat_v2']}")'''

UPLOAD = '''CARD = """@@CARD@@"""
(OUT / "README.md").write_text(CARD, encoding="utf-8")
api.create_repo(NEW_MODEL, private=True, exist_ok=True)
api.upload_folder(repo_id=NEW_MODEL, folder_path=str(OUT))
if PUBLIC:
    api.update_repo_settings(NEW_MODEL, private=False)
print(f"https://huggingface.co/{NEW_MODEL}", "(public)" if PUBLIC else "(private)")'''

DEMO = '''# The changes in the demo: each old text must be there exactly once
CHANGES = {
    "app.py": [
        ('CHAT_MODEL = os.environ.get("CHAT_MODEL", "vigsK/hinglishify-gemma-3-1b-chat")',
         'CHAT_MODEL = os.environ.get("CHAT_MODEL", "vigsK/hinglishify-gemma-3-1b-chat")\\n'
         'CHAT_V2_MODEL = os.environ.get("CHAT_V2_MODEL", "vigsK/hinglishify-gemma-3-1b-chat-v2")'),
        ('MAX_CHARS = 300', 'CHAT_V2 = "Everyday and chat spelling, experimental (run F)"\\nMAX_CHARS = 300'),
        ('(CHAT, "chat"),', '(CHAT, "chat"), (CHAT_V2, "chat_v2"),'),
        ('CHAT: Transliterator(CHAT_MODEL, counts=counts),', 'CHAT: Transliterator(CHAT_MODEL, counts=counts),\\n          CHAT_V2: Transliterator(CHAT_V2_MODEL, counts=counts),'),
        ('gr.Radio([FINAL, CHAT, ORIGINAL]', 'gr.Radio([FINAL, CHAT, CHAT_V2, ORIGINAL]')],
    "README.md": [
        ('- vigsK/hinglishify-gemma-3-1b-chat\\n', '- vigsK/hinglishify-gemma-3-1b-chat\\n- vigsK/hinglishify-gemma-3-1b-chat-v2\\n'),
        ('Three models to choose from', 'Four models to choose from'),
        ('trained further on shortened chat spellings,', 'trained further on shortened chat spellings, a second **experimental** one (run F), trained from the start with everyday sentences and chat spellings,')],
}
NEW = Path("demo-new")
NEW.mkdir(exist_ok=True)
for file, changes in CHANGES.items():
    old = text = Path("demo", file).read_text(encoding="utf-8")
    if "chat-v2" not in old:                    # otherwise the demo already has run F
        for before, after in changes:
            assert text.count(before) == 1, f"{file} has changed since this notebook was made: {before!r}"
            text = text.replace(before, after)
    (NEW / file).write_text(text, encoding="utf-8")
    print("\\n".join(difflib.unified_diff(old.splitlines(), text.splitlines(), f"{file} now", f"{file} new", lineterm="", n=0)))
(NEW / "examples.json").write_text(json.dumps(examples, ensure_ascii=False, indent=1), encoding="utf-8")


def wait_for_demo(minutes=20):
    """Wait until the demo runs the newest upload. Returns its last state."""
    newest, state = demo_api.space_info(SPACE).sha, ""
    for _ in range(minutes * 4):
        time.sleep(15)
        now = demo_api.get_space_runtime(SPACE)
        if now.stage != state:
            state = now.stage
            print("demo:", state, flush=True)
        if state.endswith("ERROR") or (state == "RUNNING" and now.raw.get("sha", newest) == newest):
            break
    return state


if not PUBLIC:
    print("\\nNothing changed in the demo. Set PUBLIC = True in the first cell to add run F")
else:
    demo_api.upload_folder(repo_id=SPACE, repo_type="space", folder_path=str(NEW), commit_message="Add run F")
    state = wait_for_demo()
    if state.endswith("ERROR"):
        demo_api.upload_folder(repo_id=SPACE, repo_type="space", folder_path="demo", allow_patterns=[f.name for f in NEW.iterdir()], commit_message="Go back to the version before run F")
        raise RuntimeError(f"the demo did not start ({state}), so the old version was put back. Its Logs page says why")
    if state != "RUNNING":
        print("The demo is still starting. Look at its page in a few minutes")
    print(f"https://huggingface.co/spaces/{SPACE}\\nTry run F there with your own text")'''

CARD = '''---
license: gemma
language:
- hi
base_model: google/gemma-3-1b-it
base_model_relation: finetune
library_name: transformers
pipeline_tag: text-generation
tags:
- transliteration
- hindi
- hinglish
- lora
---

# HINGLISHIFY chat v2: everyday sentences and chat spellings

Roman ↔ Hindi transliteration, trained with more everyday sentences and shortened spellings such as `kl mil rhe h`. It changes the letters, not the language: it does not translate.

**This is an experiment (run F), not the final model.** The final model is [hinglishify-gemma-3-1b](https://huggingface.co/vigsK/hinglishify-gemma-3-1b) (run C).

- **Try it:** [demo](https://huggingface.co/spaces/kv590/hinglishify)
- **Code and evaluation:** [GitHub](https://github.com/vigsK/hinglishify)

## Use it

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "vigsK/hinglishify-gemma-3-1b-chat-v2"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32, attn_implementation="eager")

def ask(text):      # "Roman to Hindi: ..." or "Hindi to Roman: ..."
    ids = tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    out = model.generate(**ids, max_new_tokens=200, do_sample=False, top_k=None, top_p=None)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

print(ask("Roman to Hindi: kl mil rhe h"))
print(ask("Hindi to Roman: नमस्ते दोस्त"))
```

- Type Roman text in lower case, because training did.
- Keep `eager` attention. The default attention gave wrong answers for some batches on a Kaggle T4.
- This short example is the model alone. The demo also uses two fixes: the model may not write the same vowel sign or dot twice in a row, and `word_counts.json` helps to choose between 4 answers for a single Roman word.
- `lora/` has only the trained changes (104 MB), for use with the original Gemma.

## Training

LoRA (rank 32) on the original Gemma, 3 passes. The best step (4,347) was chosen on validation. All data comes from the Hindi part of [Dakshina](https://github.com/google-research-datasets/dakshina):

- the final model's training data
- a shortened copy of the Roman → Hindi sentences, made by rules: `nahi` → `nhi`
- up to 5,000 everyday Wikipedia sentences per pass. Each Roman word is a spelling that people wrote in Dakshina

## Results

Capitals and punctuation are ignored.

| | Final model (run C) | Chat, first version (run E) | This model (run F) |
|---|---|---|---|
| 30 chat messages as typed, word error rate ↓ | 33.7 | 21.8 | **16.8** |
| The same messages, clean spelling, word error rate ↓ | **9.4** | 9.9 | 10.4 |
| 50 slang and very short messages, word error rate ↓ | 44.6 | 24.8 | **19.8** |
| 508 shortened validation sentences, word error rate ↓ | 28.1 | 20.6 | **17.8** |
| Test: Roman → Hindi sentences, word error rate ↓ | 19.3 | 18.5 | **15.8** |
| Test: Hindi → Roman sentences, word error rate ↓ | **27.8** | 28.2 | 29.0 |
| Test: Roman → Hindi words, exact match ↑ | **50.1** | 48.2 | 47.7 |
| Test: Hindi → Roman words, exact match ↑ | 63.7 | **65.9** | 63.2 |

- The test scores were made after run C was chosen as the final model, for comparison only.
- Rules like the ones used in training made the shortened validation sentences, so those scores are a little flattering.

## Limits

- **Single Roman words and Hindi → Roman sentences** are a little worse than in the final model.
- **It can get stuck** and repeat itself in a long sentence: 7 of 10,000 test sentences.
- **The chat sets are small,** were not collected from real chats, and had been read before this model was built.
- **Shortened spellings in training are made by rules,** not collected from real chats.
- **English, names and rare words** are often wrong.
- **Hindi only.** Answers can contain mistakes, so check them before using them for anything important.

## Licence

Gemma is provided under and subject to the Gemma Terms of Use found at [gemma.ai/resources/terms](https://gemma.ai/resources/terms). A copy is in `GEMMA_TERMS.html`, and the notice is in `NOTICE`. By using this model you agree to those terms, including the use restrictions in section 3.2 and the [Prohibited Use Policy](https://gemma.ai/resources/prohibited-use/).

**Modified files:** the model weights were changed from the original `google/gemma-3-1b-it` by the fine-tuning described above.

`word_counts.json` is made from Dakshina's Hindi Wikipedia text (Roark et al., 2020), which is licensed under CC BY-SA 4.0. The file has the same licence.
'''


def main(path=ROOT / "notebooks/publish_run_f.ipynb"):
    cells = [("markdown", INTRO)] + [("code", x) for x in (CONFIG, INSTALL, SETUP, FILES, BUILD, UPLOAD.replace("@@CARD@@", CARD), DEMO)]
    made = [{"id": f"cell-{n}", "cell_type": kind, "metadata": {}, "source": text, **({"outputs": [], "execution_count": None} if kind == "code" else {})}
            for n, (kind, text) in enumerate(cells)]
    meta = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
            "accelerator": "GPU", "colab": {"gpuType": "T4"}}
    Path(path).write_text(json.dumps({"cells": made, "metadata": meta, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
