import io
import tarfile

import get_data


def test_only_the_hindi_files_are_kept(tmp_path):
    names = ["hi/lexicons/a.tsv", "hi/romanized/b.txt", "ta/lexicons/c.tsv", "hi/native_script_wikipedia/hi.wiki-filt.valid.text.shuf.txt.gz",
             "hi/native_script_wikipedia/hi.wiki-filt.train.text.shuf.txt.gz"]
    with tarfile.open(tmp_path / "x.tar", "w") as tar:
        for name in names:
            info = tarfile.TarInfo(f"dakshina_dataset_v1.0/{name}")
            info.size = 2
            tar.addfile(info, io.BytesIO(b"ok"))
    get_data.main((tmp_path / "x.tar").as_uri(), tmp_path / "data")
    found = {str(p.relative_to(tmp_path / "data")) for p in (tmp_path / "data").rglob("*") if p.is_file()}
    assert found == {names[0], names[1], names[4]}
