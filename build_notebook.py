"""Pack the repo's code into one Kaggle notebook: python build_notebook.py"""
import json
from pathlib import Path

FILES = ["pytest.ini", "translit/__init__.py", "translit/normalize.py", "translit/data.py", "translit/prompts.py",
         "translit/generate.py", "train.py", "tests/conftest.py", "tests/test_normalize.py", "tests/test_data.py",
         "tests/test_prompts.py", "tests/test_train.py"]
VERSIONS = "transformers==5.27.1 peft==0.22.0"

cells = []
text = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s.strip("\n")})

text("""# Hindi transliteration: training run A

**Before running:** Settings > Accelerator > **GPU T4 x2**, Internet **on**, and Add-ons > Secrets > attach **HF_TOKEN**.

1. Leave `RUN_FULL = False` and choose **Run All**. This runs the checks only.
2. If the last cell says **ALL CHECKS PASSED**, set `RUN_FULL = True`.
3. Choose **Save Version > Save & Run All**. It repeats the checks, then trains. You can close the laptop.""")
code("""
RUN_FULL = False      # True only for the overnight run
RESUME = False        # True to continue a run that was cut off
HF_USER = "vigsK"
MAX_HOURS = 9
""")
code(f"""
!nvidia-smi --query-gpu=name,memory.total --format=csv
!pip install -q {VERSIONS} pytest
import json, math, os, subprocess, sys, time
from pathlib import Path
import torch
assert torch.cuda.is_available(), "Turn on the GPU in Settings"
os.environ["CUDA_VISIBLE_DEVICES"] = "0"          # one GPU keeps the run simple
os.environ["TOKENIZERS_PARALLELISM"] = "false"
""")
code("""
# The token stays in Kaggle Secrets. Never print it.
from kaggle_secrets import UserSecretsClient
os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")
from huggingface_hub import HfApi
api, CKPT = HfApi(), f"{HF_USER}/gemma-3-1b-hindi-translit-checkpoints"
assert api.whoami()["name"] == HF_USER, "The token belongs to another account"
api.auth_check("google/gemma-3-1b-it")            # fails if Gemma access is not granted
api.create_repo(CKPT, private=True, exist_ok=True)  # fails if the token cannot write
print("Hugging Face access is ready")
""")
code("import base64\nfiles = json.loads(r'''" + json.dumps({f: Path(f).read_text(encoding="utf-8") for f in FILES}, ensure_ascii=True).replace("'''", "\\u0027\\u0027\\u0027") + """''')
os.makedirs("/kaggle/working/run", exist_ok=True)
os.chdir("/kaggle/working/run")
for name, body in files.items():
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    Path(name).write_text(body, encoding="utf-8")
print(len(files), "files written")""")
code("""
# Hindi only. The archive is streamed, so the full 2 GB is never stored.
if not Path("data/hi").exists():
    Path("data").mkdir(exist_ok=True)
    subprocess.run("curl -sSL --fail https://storage.googleapis.com/gresearch/dakshina/dakshina_dataset_v1.0.tar"
                   " | tar -xf - -C data --strip-components=1 --wildcards '*/hi/lexicons/*' '*/hi/romanized/*'", shell=True, check=True)
print(sorted(p.name for p in Path("data/hi").iterdir()))
""")
code("""
def run(*args):
    \"\"\"Run train.py, show its output, and return its summary.\"\"\"
    t = time.time()
    subprocess.run([sys.executable, "train.py", *map(str, args)], check=True)
    print(f"took {(time.time() - t) / 60:.1f} min")
    return json.loads((Path(args[args.index("--out") + 1]) / "summary.json").read_text())

# Check 1: tests, including the leak test
subprocess.run([sys.executable, "-m", "pytest", "-q"], check=True)
""")
code("""
# Check 2: can it memorise 64 rows? If not, the labels or the prompt are wrong.
s = run("--overfit", 64, "--max-steps", 200, "--eval-every", 1000, "--out", "outputs/overfit")
assert s["reproduced"] >= 60, s
""")
code("""
# Check 3: speed and stability of both number formats
speed = {}
for dtype in ("fp32", "bf16"):
    try:
        speed[dtype] = run("--max-steps", 100, "--eval-every", 1000, "--dtype", dtype, "--out", f"outputs/speed-{dtype}")
    except subprocess.CalledProcessError:
        print(dtype, "failed")
assert speed, "both formats failed"
DTYPE = min(speed, key=lambda d: speed[d]["sec_per_step"])
SEC = speed[DTYPE]["sec_per_step"]
MAX_STEPS = min(3178, math.floor(MAX_HOURS * 0.9 * 3600 / SEC))
print({d: (round(v["sec_per_step"], 2), round(v["peak_gb"], 1)) for d, v in speed.items()}, "(seconds per step, peak GB)")
print(f"use {DTYPE}: {MAX_STEPS} steps = {MAX_STEPS / 1589:.2f} epochs, about {MAX_STEPS * SEC / 3600:.1f} hours plus validation")
""")
code("""
# Checks 4 and 5: stop, resume, and upload a checkpoint
common = ["--max-steps", 20, "--eval-every", 1000, "--dtype", DTYPE, "--out", "outputs/check", "--hub-repo", CKPT]
assert run(*common, "--stop-at", 10)["step"] == 10
assert run(*common, "--resume")["step"] == 20
assert "check/last/state.pt" in api.list_repo_files(CKPT), "the checkpoint did not reach Hugging Face"
print(f"ALL CHECKS PASSED. Full run: {DTYPE}, {MAX_STEPS} steps, about {MAX_STEPS * SEC / 3600:.1f} hours")
""")
code("""
# The full run
if RUN_FULL:
    extra = []
    if RESUME:
        from huggingface_hub import snapshot_download
        snapshot_download(CKPT, allow_patterns="A/*", local_dir="outputs")
        MAX_STEPS = torch.load("outputs/A/last/state.pt", map_location="cpu")["max_steps"]
        extra = ["--resume"]
    print(run("--max-steps", MAX_STEPS, "--dtype", DTYPE, "--max-hours", MAX_HOURS, "--out", "outputs/A", "--hub-repo", CKPT, *extra))
else:
    print("Checks only. Set RUN_FULL = True, then Save Version > Save & Run All.")
""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
      "accelerator": "GPU"}, "nbformat": 4, "nbformat_minor": 5}
for i, c in enumerate(cells):
    c["id"] = f"cell-{i}"
Path("kaggle_train.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"kaggle_train.ipynb: {len(cells)} cells")
