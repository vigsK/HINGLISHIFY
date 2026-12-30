from translit.normalize import clean_native, clean_roman, first_line, score_view


def test_native_digits_and_joiners():
    assert clean_native("१२  नमस्ते") == "12 नमस्ते"
    assert clean_native("క్\u200cష") == "క్ష"


def test_roman_is_lowercased():
    assert clean_roman("  Yah  Bharat hai ") == "yah bharat hai"


def test_main_view():
    assert score_view("यह सत्य है।", "native", "main") == "यह सत्य है"
    assert score_view("Bharat's 3-year", "roman", "main") == "bharats 3 year"


def test_vowel_signs_survive():
    for w in ["हिन्दी", "తెలుగు"]:
        assert score_view(w, "native", "main") == w


def test_strict_keeps_punctuation():
    assert score_view("Haan,  theek!", "roman", "strict") == "haan, theek!"
    assert score_view("१२ लोग।", "native", "strict") == "१२ लोग।"


def test_first_line():
    assert first_line("\n नमस्ते \nThis means hello") == "नमस्ते"
    assert first_line("") == ""
