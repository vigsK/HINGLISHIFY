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
from transliterate import FINAL, EXTENDED as EXTENDED_REPO, Transliterator, direction_of

# A folder also works, for testing
EXTENDED_MODEL = os.environ.get("EXTENDED_MODEL", EXTENDED_REPO)
LORA_MODEL = os.environ.get("LORA_MODEL", FINAL)
EXTENDED, LORA = "Hinglishify-Gemma-3-1B-Extended", "Hinglishify-Gemma-3-1B-LoRA"
WEIGHTS = {EXTENDED: 0.6, LORA: 0.5}       # the model's share against word counts, as in each run's scores
MAX_CHARS = 300

# Example messages with saved answers, so choosing one needs no GPU. A missing answer is made live
EXAMPLES = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
KEYS = {"run_g": (EXTENDED, True), "run_g_alone": (EXTENDED, False), "lora": (LORA, True), "lora_alone": (LORA, False)}
SAVED = {(message, *KEYS[key]): answer for group in EXAMPLES.values() for message, a in group.items() for key, answer in a.items()}


extended = EXTENDED_MODEL if os.path.isdir(EXTENDED_MODEL) else snapshot_download(EXTENDED_MODEL)
models = {EXTENDED: Transliterator(extended), LORA: Transliterator(LORA_MODEL)}
# Both models use the same helpers, whose files are on the Extended model's page
helpers = Combiner(extended)
counts = json.loads(Path(extended, "word_counts.json").read_text(encoding="utf-8"))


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


# The two sides of the language bar. The arrows between them swap the sides
NAMES = {"r2n": ("Hindi in Roman", "Hindi in Devanagari"), "n2r": ("Hindi in Devanagari", "Hindi in Roman")}
HINTS = {"r2n": "yr koi jugaad kr de", "n2r": "कल 5 बजे मिलते हैं"}
OTHER = {"r2n": "n2r", "n2r": "r2n"}


def parts(direction, text=""):
    """The direction, and what depends on it: both names, and the length of the text."""
    left, right = NAMES[direction]
    size = len(" ".join((text or "").split()))
    return direction, f"<span>{left}</span>", f"<span>{right}</span>", f"<span>{size} / {MAX_CHARS}</span>"


def follow(text, direction):
    """The letters decide the direction, so the bar turns by itself when someone types the other script."""
    return parts(direction_of(text) if any(c.isalpha() for c in text or "") else direction, text)


def swap(text, answer, direction):
    """The arrows: turn the direction around, and the answer becomes the new question."""
    if (text or "").strip() and not answer:
        gr.Info("Convert the text first. Then the arrows turn the answer back.")
        return text, answer, *parts(direction, text)
    return gr.update(value=answer, placeholder=HINTS[OTHER[direction]]), "", *parts(OTHER[direction], answer)


def empty():
    """An empty answer box."""
    return gr.update(value="", placeholder="Answer")


def failed():
    """No answer, so an older one must not stay on screen next to a new question or another model."""
    return gr.update(value="", placeholder="No answer. If the free GPU limit is used up, sign in to Hugging Face or try again tomorrow. The first four examples always work.")


def convert_back(text, choice, use_helpers):
    """After a swap. An empty box only changes the direction."""
    return respond(text, choice, use_helpers) if (text or "").strip() else ""


INDICXLIT, LLMS = "https://aclanthology.org/2023.findings-emnlp.4/", "https://arxiv.org/abs/2505.19851"
OURS = "https://huggingface.co/vigsK/hinglishify-gemma-3-1b-extended"
# Name, percent wrong, and the page the score comes from
WORDS = [("IndicXlit + word counts", 27.6, INDICXLIT), ("GPT-4.5", 29.3, LLMS), ("GPT-4o", 30.9, LLMS), ("Ours: Extended + helpers", 34.2, OURS),
         ("IndicXlit", 39.5, INDICXLIT), ("Gemma 3 27B", 47.9, LLMS)]


def compare(title, note, scores, longest):
    """Bars for our model (blue) and published scores (gray), best first. The longest bar shows `longest` percent."""
    rows = "".join(f'<dt><a href="{page}" target="_blank" rel="noopener">{name}</a></dt><dd title="{name}: {score}% wrong, {100 - score:.1f}% right">'
                   f'<i class="{"" if name.startswith("Ours") else "base"}" style="width:{80 * score / longest:.1f}%"></i>{score}</dd>'
                   for name, score, page in scores)
    return f'<div class="chart"><b>{title}</b><p>{note}</p><dl>{rows}</dl></div>'


BENCHMARK = (
    "<h2>Compared with other models</h2><div class='grid wide'>"
    + compare("Single words", "2,500 test words, % wrong (lower is better)", WORDS, 47.9) + "</div>"
    "<details><summary>Where the tests differ</summary><ul>"
    "<li>We did not run the other models. Each name links to the page its score comes from.</li>"
    "<li><b>Ours:</b> the helpers use word counts. Plain IndicXlit does not. Without the helpers, Extended gets 46.6 wrong.</li>"
    "<li><b>IndicXlit:</b> same scoring rule as ours, but a stricter test. It removed every test word from training. Extended's training could include 521 of the 2,500. On the other words, Extended + helpers gets 39.2 wrong.</li>"
    "<li><b>GPT-4.5, GPT-4o and Gemma 3 27B:</b> scored on all 4,451 spelling pairs of the same list. Counted that way, Extended + helpers would get about 35.1 wrong.</li>"
    "<li>We found no published score to compare for Hindi → Roman.</li></ul></details>")
# The look of a translation page: one language bar and two boxes side by side. Always dark: soft grays, off-white text, one muted blue
CSS = """
:root, body, .gradio-container {color-scheme: dark; background: #1f2123 !important}
.gradio-container, .gradio-container.dark, .dark .gradio-container {--blue: #93b4cc; --button: #3d6480; --soft: #2f3a42; --line: #3c4043; --panel: #282b2d; --ink: #dcdcd8; --quiet: #a3a7a8; --page: #1f2123; 
  --body-background-fill: var(--page); --background-fill-primary: var(--page); --background-fill-secondary: var(--panel); --block-background-fill: var(--page);
  --body-text-color: var(--ink); --body-text-color-subdued: var(--quiet); --block-info-text-color: var(--quiet); --block-label-text-color: var(--quiet); --border-color-primary: var(--line);
  --checkbox-background-color: var(--panel); --checkbox-border-color: #6f7476; --checkbox-background-color-selected: var(--button); --checkbox-border-color-selected: var(--button); --checkbox-label-text-color: var(--ink);
  --link-text-color: var(--blue); --link-text-color-hover: var(--ink); --link-text-color-visited: var(--blue); --color-accent: var(--blue); --loader-color: var(--blue);
  color: var(--ink); max-width: none !important; padding: 0 !important}
.gradio-container > .main, .gradio-container main {max-width: 1180px !important; margin: auto; padding: 0 20px 32px !important}
.gradio-container .html-container {padding: 0 !important}
#top {border-bottom: 1px solid var(--line); padding: 14px 4px; overflow: visible}
#top h1 {font-size: 22px; font-weight: 400; margin: 0; color: var(--quiet)}
#top h1 b {color: var(--blue); font-weight: 500}
/* model choice, as pills */
#settings {display: flex; justify-content: flex-start; align-items: center; gap: 12px 24px; margin-top: 4px}
#settings > * {border: 0 !important; background: none !important; box-shadow: none !important; padding: 0 !important; flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; max-width: 100%; margin: 0 !important}
#models, #models .wrap {width: auto !important; flex-wrap: nowrap; gap: 10px}
#models label {border: 1px solid var(--line); border-radius: 18px; background: none; padding: 7px 16px; color: var(--quiet); font-weight: 500; box-shadow: none}
#models label.selected {background: var(--soft); color: var(--blue); border-color: var(--soft)}
#models label input {position: absolute; opacity: 0; width: 1px; height: 1px}
#models label:focus-within, #swap:focus-visible, #convert:focus-visible, #clear:focus-visible {outline: 2px solid var(--blue); outline-offset: 2px}
#models label span {margin: 0}
#helpers span {color: var(--ink)}
/* the card: language bar on top, two boxes below */
#card {border: 1px solid var(--line); border-radius: 8px; overflow: hidden; gap: 0; background: var(--page); padding: 0}
#card > *, #card .styler {gap: 0 !important; background: none; border: 0}
#bar {display: grid !important; grid-template-columns: 1fr 56px 1fr; align-items: center; border-bottom: 1px solid var(--line) !important; gap: 0; height: 52px}
#bar > * {min-width: 0 !important; border: 0 !important; background: none !important; padding: 0 !important}
#bar span {display: block; text-align: center; color: var(--blue); font-size: 15px; font-weight: 500; line-height: 20px}
#swap {justify-self: center; width: 40px !important; height: 40px; min-width: 40px !important; border-radius: 50%; border: 0; background: none; box-shadow: none; font-size: 0; color: var(--quiet); transition: transform .2s, background .2s}
#swap::before {content: ""; width: 24px; height: 24px; background: currentColor; mask: var(--arrows) center / contain no-repeat; -webkit-mask: var(--arrows) center / contain no-repeat;
  --arrows: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M17 4l4 4-4 4V9H7V7h10V4zM7 12v3h10v2H7v3l-4-4 4-4z'/%3E%3C/svg%3E")}
#swap:hover {background: var(--soft); color: var(--blue)}
#swap:active {transform: rotate(180deg)}
#boxes {gap: 0; align-items: stretch}
#boxes > .column {gap: 0; min-width: min(100%, 320px) !important; padding: 0}
#boxes > .column:last-child {background: var(--panel); border-left: 1px solid var(--line)}
#question, #answer {border: 0 !important; background: none !important; box-shadow: none !important; padding: 8px 12px 0 !important}
#question textarea, #answer textarea {border: 0 !important; background: none !important; box-shadow: none !important; font-size: 24px !important; line-height: 32px !important; color: var(--ink); -webkit-text-fill-color: currentColor; min-height: 168px}
#question textarea::placeholder, #answer textarea::placeholder {color: var(--quiet); -webkit-text-fill-color: var(--quiet); opacity: .85}
.foot {align-items: center; padding: 8px 16px 12px; gap: 12px; flex-wrap: nowrap; min-height: 60px}
.foot > * {flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; border: 0 !important; background: none}
#count {margin-left: auto; color: var(--quiet); font-size: 12px}
#convert {background: var(--button) !important; color: #f1f1ee !important; border-radius: 4px; padding: 8px 24px; font-size: 14px; font-weight: 500; box-shadow: none}
#convert:hover {filter: brightness(1.12)}
#clear {color: var(--blue); background: none; font-size: 14px; font-weight: 500; padding: 8px 12px; border-radius: 4px; box-shadow: none}
#clear:hover {background: var(--soft)}
.note, .note p {color: var(--quiet); font-size: 13px; margin: 0}
/* examples, as chips */
#examples .gallery {gap: 8px; border: 0}
#examples button {border: 1px solid var(--line); border-radius: 16px; background: none; color: var(--ink); padding: 6px 14px; font-size: 14px; text-align: left}
#examples button:hover {background: var(--soft); color: var(--blue)}
/* the comparison */
.words {font-size: 15px; line-height: 1.5; color: var(--ink)}
.words h2 {font-size: 20px; line-height: 1.25; font-weight: 400; margin: 20px 0 4px}
.words .chart > p {font-size: 13px; margin: 0 0 6px; color: var(--quiet)}
.words .chart {max-width: 720px}
.words dl {display: grid; grid-template-columns: 172px 1fr; gap: 6px 10px; align-items: center; margin: 0; font-size: 14px; line-height: 1.3}
.words a {color: inherit; text-decoration: none}
.words a:hover, .words a:focus {text-decoration: underline}
.words details {margin-top: 12px; font-size: 14px}
.words summary {cursor: pointer; font-weight: 500; color: var(--blue)}
.words li {margin: 4px 0 4px 20px; list-style: disc}
.words dd {display: flex; align-items: center; gap: 8px; margin: 0; font-variant-numeric: tabular-nums}
.words dd i {flex: none; height: 14px; border-radius: 0 4px 4px 0; background: #7ba0ba}
.words dd i.base {background: #565b5e}
@media (max-width: 700px) {
  #boxes > .column:last-child {border-left: 0; border-top: 1px solid var(--line)}
  #question textarea, #answer textarea {font-size: 20px !important; line-height: 28px !important; min-height: 112px}
  #bar span {font-size: 14px; line-height: 18px}
}
"""
DARK = "() => document.body.classList.add('dark')"        # so Gradio's own messages are dark too
THEME = gr.themes.Base(primary_hue="blue", neutral_hue="gray", radius_size="sm",
                       font=[gr.themes.GoogleFont("Roboto"), gr.themes.GoogleFont("Noto Sans Devanagari"), "Arial", "sans-serif"])


with gr.Blocks(title="HINGLISHIFY") as demo:
    gr.HTML("<h1><b>HINGLISHIFY</b> Sarvam Assignment Demo</h1>", elem_id="top")
    with gr.Row(elem_id="settings"):
        choice = gr.Radio([("LoRA (final)", LORA), ("Extended", EXTENDED)], value=LORA, show_label=False, container=False, elem_id="models")
        use_helpers = gr.Checkbox(value=True, label="Helpers", info="Best for single words and complex prompts. Not suited to chat prompts.", container=False, elem_id="helpers")
    direction = gr.State("r2n")
    with gr.Column(elem_id="card"):
        with gr.Row(elem_id="bar"):
            left = gr.HTML(parts("r2n")[1])
            arrows = gr.Button("Swap direction", elem_id="swap")
            right = gr.HTML(parts("r2n")[2])
        with gr.Row(elem_id="boxes"):           # side by side on a wide screen, one below the other on a phone
            with gr.Column():
                text = gr.Textbox(label="Your text", show_label=False, container=False, lines=5, placeholder=HINTS["r2n"], elem_id="question")
                with gr.Row(elem_classes="foot"):
                    button = gr.Button("Convert", variant="primary", elem_id="convert")
                    clear = gr.Button("Clear", elem_id="clear")
                    count = gr.HTML(parts("r2n")[3], elem_id="count")
            with gr.Column():
                output = gr.Textbox(label="Answer", show_label=False, container=False, lines=5, interactive=False, placeholder="Answer", elem_id="answer")
    gr.Markdown("Use the arrows to turn the answer back into the other script.", elem_classes="note")

    inputs, bar = [text, choice, use_helpers], [direction, left, right, count]
    quiet = dict(api_visibility="private", show_progress="hidden")
    answers = [gr.on([button.click, text.submit], respond, inputs, output, api_name="respond")]
    text.change(follow, [text, direction], bar, trigger_mode="always_last", **quiet)       # typed, pasted, or from an example
    text.input(empty, None, output, trigger_mode="always_last", **quiet)              # new text makes the old answer wrong
    clear.click(lambda direction: ("", empty(), *parts(direction)), direction, [text, output, *bar], **quiet)
    for setting in (choice, use_helpers):
        answers.append(setting.input(switch, [*inputs, output], output, api_visibility="private"))
    with gr.Column(elem_id="examples"):         # choosing one fills in the text, then shows its answer
        examples = gr.Examples(list(EXAMPLES["fun"]), text, label="Try one", examples_per_page=20, cache_examples=False)
    answers.append(examples.load_input_event.success(respond, inputs, output, api_visibility="private"))
    answers.append(arrows.click(swap, [text, output, direction], [text, output, *bar], **quiet).success(
        convert_back, inputs, output, api_visibility="private"))
    for event in answers:
        event.failure(failed, None, output, **quiet)

    gr.HTML(BENCHMARK, elem_classes="words")
    gr.Markdown("Sign in to Hugging Face if you reach the free daily limit. "
                "Scores: [LoRA](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-lora), [Extended](https://huggingface.co/vigsK/hinglishify-gemma-3-1b-extended) · [Code](https://github.com/vigsK/hinglishify)", elem_classes="note")

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS, js=DARK)
