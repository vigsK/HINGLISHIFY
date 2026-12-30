"""Choosing between the model's top answers with Hindi word counts."""
import math

from translit import rerank as R
from translit.data import Item, val_items

GUESSES = [["घुमती", math.log(0.40)], ["घूमती", math.log(0.35)], ["गुमती", math.log(0.10)], ["घुमति", math.log(0.05)]]
COUNTS = {"घूमती": 250, "घुमती": 3, "गुमती": 5}


def test_a_common_word_beats_a_slightly_likelier_guess():
    assert R.pick(GUESSES, COUNTS, 0.9) == "घूमती"


def test_weight_one_keeps_the_models_first_answer():
    assert R.pick(GUESSES, COUNTS, 1.0) == "घुमती"


def test_a_sure_model_is_not_overruled():
    assert R.pick([["दीन", math.log(0.9)], ["दिन", math.log(0.05)]], {"दिन": 1000}, 0.9) == "दीन"


def test_unknown_words_keep_the_models_order():
    assert R.pick(GUESSES, {}, 0.5) == "घुमती"


def test_words_are_counted_without_punctuation():
    assert R.count_words(["कल मिलते हैं।", "कल, 5 abc", "मिलते"]) == {"कल": 2, "मिलते": 2}     # seen once: maybe a typo


def test_best_weight_prefers_the_model_when_tied():
    item = Item("x", "hi", "r2n", "word", "ghumti", ("घूमती",), "घूमती")
    assert R.best_weight([item], [GUESSES], COUNTS)[0] == 0.9          # the highest weight that is still right
    assert R.best_weight([item], [GUESSES], {})[0] == 1.0


def test_tuning_words_are_not_validation_words():
    tune, val = R.tune_items("data", "hi"), [i for i in val_items("data", "hi") if i.kind == "word"]
    assert len(tune) == 1000 and all((i.direction, i.kind) == ("r2n", "word") for i in tune)
    assert not {w for i in tune for w in i.refs} & {w for i in val for w in (i.native, *i.refs)}
    assert not {i.source for i in tune} & {i.source for i in val}
