"""Run C's generated pairs: choosing sentences, the filter, and the guard against held-out text."""
import json

import pytest

import make_pairs
from translit import pairs as P
from translit.data import test_items as get_test_items

PAIR = "यह खटपटाहटी बहुत नया शब्द है।\tyah khatpatahati bahut naya shabd hai.\n"


def test_accept():
    assert P.accept("उसने 5 दरवाज़े खोले।", "usne 5 darwaze khole.")
    assert not P.accept("उसने दरवाज़ा खोला।", "usne darwaza")               # a word is missing
    assert not P.accept("उसने 5 दरवाज़े खोले।", "usne 6 darwaze khole.")      # the number changed
    assert not P.accept("उसने दरवाज़ा खोला।", "usne दरवाज़ा khola")          # not Roman


def test_a_spelling_that_a_person_used_is_always_allowed():
    human = P.human_spellings("data", "hi")
    assert P.accept("गई", "gayi", human) or P.accept("गई", "gai", human)      # short words mostly rely on this list
    assert not P.accept("एसिड", "acid") and P.accept("एसिड", "acid", {("एसिड", "acid")})     # a person's spelling is allowed


def test_only_clean_new_sentences_are_chosen(root):
    # Out: repeats, a test sentence, a test word, English text, too short, and a word seen only once.
    assert sorted(P.choose(root, "hi", P.wiki_lines(root, "hi"), 10)) == ["यह खटपटाहटी बहुत नया शब्द है।", "वह खटपटाहटी से डर रहा था।"]


def test_finish_filters_and_writes_a_review_file(root):
    folder = root / "hi" / "generated"
    folder.mkdir(exist_ok=True)
    made = [["यह खटपटाहटी बहुत नया शब्द है।", "Yah khatpatahati bahut naya shabd hai."], ["वह खटपटाहटी से डर रहा था।", "vah se dar raha tha."]]
    (folder / "shard-0.jsonl").write_text("".join(json.dumps(x) + "\n" for x in made))
    assert make_pairs.main(["finish", "--data", str(root)]) == {"made": 2, "kept": 1, "kept_percent": 50.0, "new_words": 1}
    review = (folder / "review.csv").read_text(encoding="utf-8-sig").splitlines()
    assert len(review) == 2 and "yah khatpatahati" in review[1] and review[1].endswith("खटपटाहटी")


def test_held_out_text_stops_training(root):
    path = root / "hi" / "generated" / "pairs.tsv"
    path.parent.mkdir(exist_ok=True)
    test = next(i for i in get_test_items("data", "hi") if i.kind == "sent")
    path.write_text(PAIR + f"{test.native}\tx\n", encoding="utf-8")
    with pytest.raises(ValueError):
        P.load_pairs(root, "hi")
    path.write_text(PAIR, encoding="utf-8")


def test_the_shipped_pairs_are_clean():
    assert len(P.load_pairs("data", "hi")) == 6262      # load_pairs stops if any held-out text got in


def test_romanise_continues_after_a_break(tiny, tmp_path):
    folder = tmp_path / "hi" / "generated"
    folder.mkdir(parents=True)
    (folder / "chosen.json").write_text(json.dumps(["कल मिल", "नमस्ते", "क्या"]))
    (folder / "shard-0.jsonl").write_text(json.dumps(["कल मिल", "kal mil"]) + "\n")
    make_pairs.main(["romanise", "--data", str(tmp_path), "--model", tiny])
    lines = [json.loads(x) for x in (folder / "shard-0.jsonl").read_text().splitlines()]
    assert [x[0] for x in lines] == ["कल मिल", "नमस्ते", "क्या"] and lines[0][1] == "kal mil"
