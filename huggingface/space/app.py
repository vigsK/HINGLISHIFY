"""The demo: type Roman or Hindi, get the other one. It answers with the same code that was scored."""
import json
import os
from functools import lru_cache
from pathlib import Path

import spaces       # must come before torch, so the free shared GPU works
import gradio as gr
from huggingface_hub import snapshot_download

from translit.combine import Combiner
from translit.rerank import pick
from transliterate import FINAL, Transliterator, direction_of

# A folder also works, for testing
FULL_MODEL = os.environ.get("FULL_MODEL", FINAL)
LORA_MODEL = os.environ.get("LORA_MODEL", "vigsK/hinglishify-gemma-3-1b-lora")
FULL, LORA = "Hinglishify-Gemma-3-1B-Full", "Hinglishify-Gemma-3-1B-LoRA"       # runs G and F in EXPERIMENTS.md
WEIGHTS = {FULL: 0.6, LORA: 0.5}       # the model's share against word counts, as in each run's scores
MAX_CHARS = 300

# Example messages with the Full model's saved answers, so choosing one needs no GPU. The LoRA model answers them live
EXAMPLES = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
SAVED = {(message, FULL, on): a[key] for group in EXAMPLES.values() for message, a in group.items() for on, key in ((True, "run_g"), (False, "run_g_alone"))}


full = FULL_MODEL if os.path.isdir(FULL_MODEL) else snapshot_download(FULL_MODEL)
models = {FULL: Transliterator(full), LORA: Transliterator(LORA_MODEL)}
# Both models use the same helpers, whose files are on the Full model's page
helpers = Combiner(full)
counts = json.loads(Path(full, "word_counts.json").read_text(encoding="utf-8"))


@spaces.GPU(duration=15)       # a short request, so visitors get more answers from their daily allowance
def ask_model(text, choice):
    return models[choice].guess(text)


@lru_cache(maxsize=1000)       # so switching the helpers on or off does not use the GPU again
def guess(text, choice):
    return ask_model(text, choice)


def choose(text, choice, guesses, use_helpers):
    """The final answer. Without the helpers, only simple word counts choose between the answers for a single Roman word."""
    return helpers(direction_of(text), text, guesses) if use_helpers else pick(guesses, counts, WEIGHTS[choice])


def respond(text, choice, use_helpers):
    """Check the input first, so an empty box or an example does not use the GPU."""
    text = " ".join((text or "").split())
    if not text:
        raise gr.Error("Type something first.")
    if len(text) > MAX_CHARS:
        raise gr.Error(f"Please keep it under {MAX_CHARS} characters. This text has {len(text)}.")
    return SAVED.get((text, choice, use_helpers)) or choose(text, choice, guess(text, choice), use_helpers)


def switch(text, choice, use_helpers, answer):
    """Update the answer when the model or the helpers change. Nothing to do before the first answer."""
    return respond(text, choice, use_helpers) if answer and (text or "").strip() else answer


def chart(title, note, scores):
    """Small bars on a scale from 0 to 100. Only our trained models get the green color."""
    rows = "".join(f'<dt>{name}</dt><dd><i class="{"base" if name == "Original" else ""}" style="width:{0.8 * score:.1f}%"></i>{score}</dd>'
                   for name, score in scores.items())
    return f'<div class="chart"><b>{title}</b><p>{note}</p><dl>{rows}</dl></div>'


SCORES = (
    "<h2>Word errors</h2><p>Out of 100 words, how many are wrong. Shorter is better. LoRA and Full are shown without the helpers. LoRA with helpers was never scored on these sets.</p><div class='grid'>"
    + chart("Roman → Hindi", "5,000 test sentences", {"Original": 89.7, "LoRA": 15.8, "Full": 9.5, "Full + helpers": 8.9})
    + chart("Hindi → Roman", "5,000 test sentences", {"Original": 96.2, "LoRA": 29.0, "Full": 24.2, "Full + helpers": 24.2})
    + chart("Chat spelling → Hindi", "30 messages, seen while building both models", {"LoRA": 16.8, "Full": 10.4, "Full + helpers": 14.4}) + "</div>")
INDICXLIT, LLMS = "https://aclanthology.org/2023.findings-emnlp.4/", "https://arxiv.org/abs/2505.19851"
OURS = "https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full"
# Name, percent wrong, and the page the score comes from
WORDS = [("IndicXlit + word counts", 27.6, INDICXLIT), ("GPT-4.5", 29.3, LLMS), ("GPT-4o", 30.9, LLMS), ("Ours: Full + helpers", 34.2, OURS),
         ("IndicXlit", 39.5, INDICXLIT), ("Gemma 3 27B", 47.9, LLMS)]


def compare(title, note, scores, longest):
    """Bars for our model (green) and published scores (gray), best first. The longest bar shows `longest` percent."""
    rows = "".join(f'<dt><a href="{page}" target="_blank" rel="noopener">{name}</a></dt><dd title="{name}: {score}% wrong, {100 - score:.1f}% right">'
                   f'<i class="{"" if name.startswith("Ours") else "base"}" style="width:{80 * score / longest:.1f}%"></i>{score}</dd>'
                   for name, score, page in scores)
    return f'<div class="chart"><b>{title}</b><p>{note}</p><dl>{rows}</dl></div>'


BENCHMARK = (
    "<h2>Compared with other models</h2><p>Single words, Roman → Hindi, on the Dakshina test set. Out of 100 words, how many are wrong. Shorter is better.</p>"
    "<p class='key'><span><i></i>Our model</span><span><i class='base'></i>Other models, from published papers</span></p><div class='grid wide'>"
    + compare("Single words", "2,500 test words", WORDS, 47.9) + "</div>"
    "<details><summary>Where the tests differ</summary><ul>"
    "<li>We did not run the other models. Each name links to the page its score comes from.</li>"
    "<li><b>Ours:</b> the helpers use word counts. Plain IndicXlit does not. Without the helpers, Full gets 46.6 wrong.</li>"
    "<li><b>IndicXlit:</b> same scoring rule as ours, but a stricter test. It removed every test word from training. Our training could include 521 of the 2,500. On the other words, Full + helpers gets 39.2 wrong.</li>"
    "<li><b>GPT-4.5, GPT-4o and Gemma 3 27B:</b> scored on all 4,451 spelling pairs of the same list. Counted that way, Full + helpers would get about 35.1 wrong.</li>"
    "<li>We found no published score to compare for Hindi → Roman.</li></ul></details>")
CSS = """
.gradio-container {max-width: 1120px !important; margin: auto}
.words, .words .html-container {padding: 0 !important}
.words {--right: var(--primary-700); font-size: 15px; line-height: 1.5}
.dark .words {--right: var(--primary-400)}
.words h1 {font-size: 32px; line-height: 1.2; font-weight: 700; margin: 4px 0 0}
.words h2 {font-size: 22px; line-height: 1.25; font-weight: 700; margin: 16px 0 4px}
.words p {margin: 4px 0 8px}
.words .grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr)); gap: 16px 32px; margin-top: 8px}
.words .chart > p {font-size: 13px; margin: 0 0 6px; opacity: .75}
.words dl {display: grid; grid-template-columns: 96px 1fr; gap: 6px 10px; align-items: center; margin: 0; font-size: 14px; line-height: 1.3}
.words .wide {grid-template-columns: minmax(0, 720px)}
.words .wide dl {grid-template-columns: 172px 1fr}
.words .wide a {color: inherit; padding: 0; margin: 0; text-decoration: none}
.words .wide a:hover, .words .wide a:focus {text-decoration: underline}
.words .wide dd:hover i {filter: brightness(1.15)}
.words .key {display: flex; flex-wrap: wrap; align-items: center; gap: 4px 20px; font-size: 13px}
.words .key span {display: inline-flex; align-items: center; gap: 8px}
.words .key i {width: 12px; height: 12px; border-radius: 2px; background: var(--right)}
.words .key i.base {background: var(--neutral-400)}
.words details {margin-top: 12px; font-size: 14px}
.words summary {cursor: pointer; font-weight: 600}
.words li {margin: 4px 0 4px 20px; list-style: disc}
.words dd {display: flex; align-items: center; gap: 8px; margin: 0; font-variant-numeric: tabular-nums}
.words dd i {flex: none; height: 14px; border-radius: 0 4px 4px 0; background: var(--right)}
.words dd i.base {background: var(--neutral-400)}
.answer textarea {font-size: 21px !important; line-height: 1.5 !important}
"""
THEME = gr.themes.Base(primary_hue="emerald", neutral_hue="stone", radius_size="sm", font=[gr.themes.GoogleFont("Mukta"), "sans-serif"]).set(
    button_primary_background_fill="*primary_700", button_primary_background_fill_dark="*primary_700",
    button_primary_background_fill_hover="*primary_800", button_primary_background_fill_hover_dark="*primary_800",
    button_primary_text_color="white", button_primary_text_color_dark="white", color_accent="*primary_700")


with gr.Blocks(title="HINGLISHIFY") as demo:
    gr.HTML("<h1>HINGLISHIFY</h1><p>Type Hindi in English letters and get Hindi, or the other way round.</p>", elem_classes="words")
    with gr.Row(equal_height=True):         # side by side on a wide screen, one below the other on a phone
        with gr.Column():
            text = gr.Textbox(label="Your text", lines=2, placeholder="yr koi jugaad kr de")
            choice = gr.Radio([FULL, LORA], value=FULL, label="Model")
            use_helpers = gr.Checkbox(value=True, label="Helpers", info="A small letter model and word counts check every word. Best for single words. For chat spelling, turn them off.")
            button = gr.Button("Convert", variant="primary")
        with gr.Column():
            output = gr.Textbox(label="Answer", lines=5, elem_classes="answer")
    inputs = [text, choice, use_helpers]
    button.click(respond, inputs, output, api_name="respond")
    for setting in (choice, use_helpers):
        setting.input(switch, [*inputs, output], output, api_visibility="private")
    # Choosing one fills in the text, then shows its answer
    examples = gr.Examples(list(EXAMPLES["fun"]), text, label="Fun inputs", examples_per_page=20, cache_examples=False)
    examples.load_input_event.success(respond, inputs, output, api_visibility="private")

    gr.HTML(SCORES, elem_classes="words")
    gr.HTML(BENCHMARK, elem_classes="words")
    gr.Markdown("Sign in to Hugging Face if you reach the free daily limit. "
                "[All scores](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-full) · [Code](https://github.com/vigsK/hinglishify)")

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS)
