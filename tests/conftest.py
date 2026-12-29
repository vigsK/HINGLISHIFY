import os

import pytest


@pytest.fixture(scope="session")
def tok():
    transformers = pytest.importorskip("transformers")
    return transformers.AutoTokenizer.from_pretrained(os.environ.get("TOKENIZER", "google/gemma-3-1b-it"))
