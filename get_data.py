"""Download the Hindi part of Dakshina into data/hi. The 2 GB archive is streamed, so it is never stored whole.

python get_data.py
"""
import sys
import tarfile
import urllib.request
from pathlib import Path

URL = "https://storage.googleapis.com/gresearch/dakshina/dakshina_dataset_v1.0.tar"
# Word lists, romanized sentences, and the Wikipedia training text (its pages are separate from the test pages)
WANTED = ("hi/lexicons/", "hi/romanized/", "hi/native_script_wikipedia/hi.wiki-filt.train.text.shuf.txt.gz")


def main(url=URL, folder="data"):
    with urllib.request.urlopen(url) as response, tarfile.open(fileobj=response, mode="r|") as archive:
        for member in archive:
            name = member.name.split("/", 1)[-1]        # without the archive's top folder
            if member.isfile() and name.startswith(WANTED):
                path = Path(folder, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(archive.extractfile(member).read())
                print(name, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
