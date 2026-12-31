"""Make notebooks/test_run_f.ipynb, which scores run F's best model on the test set.

python notebooks/build_test_f.py        (it uses the code that build_run_f.py uploaded)
"""
import json
from pathlib import Path

from build_run_f import CODE, CONFIG, FILES, INSTALL, ROOT, SETUP, fingerprint

INTRO = """# HINGLISHIFY: run F on the test set

Scores run F's best model on Dakshina's Hindi test set, with the same code and settings as runs C and E. **Nothing is trained here.** The saved test answers of runs C and E are downloaded and scored again beside run F's.

**Before you run it**
- Let run F's training and its validation scoring finish, and decide with those results whether run F is worth keeping. The test set is only for reporting. If you choose a model with it, its scores are no longer a fair test.
- The test set has normal spelling, so it does not measure run F's main change, short chat spellings.

**How to run**
1. Choose a GPU (an L4 is enough).
2. Add your Hugging Face token as a secret called **HF_TOKEN**. It needs write access, and access to Gemma.
3. Choose **Run all**. Each finished file is uploaded at once. If the session stops, choose **Run all** again: finished files are not made again.

The results go to `eval/F-test` in the private Hugging Face repo."""

TEST_CONFIG = '''# Run F's best model: step 4,347, chosen on validation (mean CER 10.60)
MODEL = ("8050ce470a8aeab9f05cd653dd35a15f568d3df7", "1f286e5339cc803a823957df99f45ed9fe8d728690a5ae2529ca964779613cd8")
CHECKS = 12             # 3 passes with 4 checks each
OTHERS = "84ebc9bc072b91461d22db99c77e98887f02646d"         # the test answers of runs C and E
COUNTS = "6a48a27a0764bde84ca524a2e41b12fb322b92ba"         # the Hindi word counts of the final model
SAVED = "eval/F-test"   # where the results go on Hugging Face
'''

READY = '''# Training must be over, and the model must be the one that won on validation
snapshot_download(CKPT, allow_patterns="F/last/log.jsonl", local_dir="now")
log = map(json.loads, Path("now/F/last/log.jsonl").read_text().splitlines())
checks = [r["mean_cer"] for r in log if "mean_cer" in r]
best = checks.index(min(checks))
assert len(checks) >= CHECKS or len(checks) - 1 - best >= 4, f"training is not finished: {len(checks)} of {CHECKS} checks are done"
newest = api.get_paths_info(CKPT, ["F/best/adapter_model.safetensors"])[0].lfs.sha256
assert newest == MODEL[1], "run F has a newer best model than step 4,347. Update MODEL in the first cell"

snapshot_download(CKPT, revision=MODEL[0], allow_patterns="F/best/adapter*", local_dir="outputs")
found = hashlib.sha256(Path("outputs/F/best/adapter_model.safetensors").read_bytes()).hexdigest()
assert found == MODEL[1], "this is not run F's best model"
snapshot_download(CKPT, revision=COUNTS, allow_patterns="rerank/word_counts.json", local_dir="outputs")

# Dakshina (a 2 GB stream, only the Hindi files are saved)
if not Path("data/hi/native_script_wikipedia").exists():
    run("get_data.py")
print("Run F's best model and the test set are ready")'''

QUICK = '''# A rehearsal on 4 validation items per group: a mistake shows up here in minutes, without touching the test set
F = ["--name", "run-f", "--adapter", "outputs/F/best"]
RERANK = ["rerank", "--name", "run-f", "--counts", "outputs/rerank/word_counts.json"]
for job in (["predict", *F], ["candidates", *F], RERANK, ["report"]):
    run("evaluate.py", *job, "--split", "val", "--limit", 4, "--out", "results/quick")'''

TEST = '''# The test set: one answer for each of the 16,942 items, then the top 4 answers for single Roman words
import shutil
OUT = Path("results/test")
snapshot_download(CKPT, allow_patterns=f"{SAVED}/*", local_dir="saved")     # files from a session that stopped
if Path("saved", SAVED).exists():
    shutil.copytree(Path("saved", SAVED), OUT, dirs_exist_ok=True)

for file, job in (("test-run-f.jsonl", "predict"), ("candidates/test-run-f.jsonl", "candidates")):
    if not (OUT / file).exists():
        run("evaluate.py", job, *F, "--split", "test", "--out", OUT)
        api.upload_folder(repo_id=CKPT, folder_path=str(OUT), path_in_repo=SAVED)'''

REPORT = '''# Reranking (its weight is chosen on 1,000 dev words, never on the test set), then the report beside runs C and E
run("evaluate.py", *RERANK, "--split", "test", "--out", OUT)
for name in ("c", "e"):
    file = f"eval/E-test/test-run-{name}-final.jsonl"
    snapshot_download(CKPT, revision=OTHERS, allow_patterns=file, local_dir="saved")
    shutil.copy(Path("saved", file), OUT)
run("evaluate.py", "report", "--split", "test", "--out", OUT, "--compare", "run-f-final", "run-c-final", "--compare", "run-f-final", "run-e-final")
api.upload_folder(repo_id=CKPT, folder_path=str(OUT), path_in_repo=SAVED)

table = (OUT / "test-report.md").read_text(encoding="utf-8").split("## test, strict view")[0].splitlines()
print("\\nThe final version of each model, with both fixes. Exact: higher is better. CER and WER: lower is better.\\n")
print("\\n".join(x for x in table if x.startswith(("| Group", "|---")) or "-final |" in x))
print("\\nALL DONE. Everything is in", CKPT, "under", SAVED)'''


def main(path=ROOT / "notebooks/test_run_f.ipynb"):
    code = CONFIG[CONFIG.index("CODE ="):].replace("@@SHA@@", fingerprint()).replace("@@FILES@@", json.dumps(FILES))
    # The same setup as in training, without the training's memory settings
    setup = SETUP[:SETUP.index("MEMORY =")] + "print(torch.cuda.get_device_name(0))\n\n\n" + SETUP[SETUP.index("def hf_token"):]
    cells = [("markdown", INTRO)] + [("code", x) for x in (TEST_CONFIG + code, INSTALL, setup, CODE, READY, QUICK, TEST, REPORT)]
    made = [{"id": f"cell-{n}", "cell_type": kind, "metadata": {}, "source": text, **({"outputs": [], "execution_count": None} if kind == "code" else {})}
            for n, (kind, text) in enumerate(cells)]
    meta = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
            "accelerator": "GPU", "colab": {"gpuType": "L4"}}
    Path(path).write_text(json.dumps({"cells": made, "metadata": meta, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
