"""The two checks that decide whether a Roman word sounds like a Hindi word."""
import random

from translit import sounds as S
from translit.data import load_words


def test_consonant_check_on_real_pairs():
    rng = random.Random(1)
    pairs = [(n, r) for n, r, _ in rng.sample(load_words("data", "hi", "train"), 4000)]
    wrong = [r for _, r in pairs]
    rng.shuffle(wrong)
    assert sum(S.word_matches(n, r) for n, r in pairs) > 0.95 * len(pairs)
    assert sum(S.word_matches(n, r) for (n, _), r in zip(pairs, wrong)) < 0.03 * len(pairs)
    assert S.consonants("दरवाज़ा") == S.consonants("darwaza") == "drvj"
    assert not S.word_matches("शिनाख्त", "shighra")


def test_strict_sound_check():
    for native, roman in [("ख़ान", "khan"), ("प्रज्ञा", "pragya"), ("किताब", "kitab"), ("किताब", "kitaab"),
                          ("जरनल", "jarnal"), ("लोकसभा", "loksabha"), ("सातो", "sato"), ("कार्य", "kary"), ("कार्य", "karya")]:
        assert S.sounds_alike(native, roman), roman
    # Real mistakes from the first batch. The consonant check alone let them through.
    for native, roman in [("मजलिस", "jalisa"), ("गाया", "gayo"), ("रूमी", "rheem"), ("आयो", "aayom"), ("भुखमरी", "bhukhari"),
                          ("लड़का", "ladki"), ("कुंडली", "kundaliya"), ("असंयम", "asaym"), ("सुपुर्द", "supud"), ("कोर्इ", "koriy"),
                          # marked wrong by a person in the second batch
                          ("जरनल", "jaranl"), ("स्वयंसेवक", "svyamsevak"), ("प्रमापीकरण", "prmapiikaran"), ("माँगे", "mage"),
                          ("हाशियाग्रस्त", "hashijagrast"), ("हिफाज़त", "hipajat"), ("रूपेण", "roopenaa")]:
        assert not S.sounds_alike(native, roman), roman
