"""The training rows of each run, and that none of them leak held-out text."""
import random
from collections import Counter

from translit.data import Row, load_sentences, load_words, test_items as get_test_items, val_items, word_rows
from translit.normalize import score_view
from translit.recipes import extra_word_rows, run_a, run_b, run_c, vary

ROOT = "data"


def key(s):
    return score_view(s, "native", "main")


def native_side(rows):
    return {key(r.target if r.direction == "r2n" else r.source) for r in rows}


def test_run_c_rows(root):
    path = root / "hi" / "generated" / "pairs.tsv"
    path.parent.mkdir(exist_ok=True)
    path.write_text("यह खटपटाहटी बहुत नया शब्द है।\tyah khatpatahati bahut naya shabd hai.\n"
                    "वह खटपटाहटी से डर रहा था।\tvah khatpatahati se dar raha tha.\n", encoding="utf-8")
    passes = [run_c(root, "hi", number=n) for n in (0, 1)]
    assert passes[1] == run_c(root, "hi", number=1)
    generated = [{r for r in rows if r.kind == "sent" and "खटपटाहटी" in r.target + r.source} for rows in passes]
    assert [len(g) for g in generated] == [1, 1] and generated[0] != generated[1]     # each pair is used once
    assert all(r.direction == "r2n" for g in generated for r in g)                    # never as a Roman answer
    assert all(Row("hi", "r2n", "word", "khatpatahati", "खटपटाहटी") in rows for rows in passes)
    listed = {(n, r) for n, r, _ in load_words("data", "hi", "train")}
    train = {n for n, _ in listed}
    answers = [{r.source: r.target for r in rows if r.kind == "word" and r.direction == "n2r" and r.source in train} for rows in passes]
    assert all(x in listed for a in answers for x in a.items()) and sum(answers[0][n] != answers[1][n] for n in train) > 5000
    held = {key(i.native) for i in val_items("data", "hi") + get_test_items("data", "hi") if i.kind == "sent"}
    for rows in passes:
        assert not held & {key(r.target) for r in rows if r.kind == "sent" and r.direction == "r2n"}


def test_run_a_repeats_sentences():
    rows = run_a(ROOT, "hi")
    c = Counter(r.kind for r in rows)
    assert c == {"word": 66337, "sent": len(load_sentences(ROOT, "hi")[0]) * 4}
    assert rows == run_a(ROOT, "hi")


def test_run_b_extra_words_do_not_leak():
    extra = extra_word_rows(ROOT, "hi")
    native = {r.target if r.direction == "r2n" else r.source for r in extra}
    listed = {n for split in ("train", "dev", "test") for n, _, _ in load_words(ROOT, "hi", split)}
    assert len(native) > 4000 and not native & listed
    assert not {(r.direction, r.source) for r in extra} & {(r.direction, r.source) for r in word_rows(ROOT, "hi")}


def test_run_b_sentence_versions():
    spellings = {"कल": ["kal", "kall"], "मिल": ["mil"]}
    row = Row("hi", "r2n", "sent", "kal mil rahe hain kya bhai", "कल मिल रहे हैं क्या भाई")
    pairs = set(zip(row.source.split(), row.target.split())) | {("kall", "कल")}
    made = {vary(row, spellings, random.Random(i)) for i in range(200)}
    assert len(made) > 10
    for r in made:      # every roman word still sits beside its own Hindi word, in the original order
        assert set(zip(r.source.split(), r.target.split())) <= pairs and r.target in row.target
    uneven = Row("hi", "r2n", "sent", "a b", "क")
    assert vary(uneven, spellings, random.Random(0)) == uneven


def test_run_b_passes_differ_and_repeat():
    first, second = run_b(ROOT, "hi", number=0), run_b(ROOT, "hi", number=1)
    assert second == run_b(ROOT, "hi", number=1)
    sent = lambda rows: {r for r in rows if r.kind == "sent"}
    word = lambda rows: Counter(r for r in rows if r.kind == "word")
    assert word(first) == word(second) and len(first) == len(second)
    assert sent(first) == set(load_sentences(ROOT, "hi")[0]) and len(sent(second) - sent(first)) > 5000


def test_run_b_sentence_versions_do_not_leak():
    # Single words are left out: a few one-word headings are also official training words.
    held_out = [i for i in val_items(ROOT, "hi") + get_test_items(ROOT, "hi") if i.kind == "sent"]
    native = {key(i.native) for i in held_out}
    roman = {score_view(i.source, "roman", "main") for i in held_out if i.direction == "r2n"}
    for number in range(4):
        made = [r for r in run_b(ROOT, "hi", number=number) if r.kind == "sent" and r.direction == "r2n"]
        assert not native_side(made) & native
        assert not {score_view(r.source, "roman", "main") for r in made} & roman
