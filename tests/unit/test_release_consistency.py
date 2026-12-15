import zipfile

import pytest

from scripts import build_release


def test_stale_python_package_rejected_before_writing_plugin(tmp_path, monkeypatch):
    monkeypatch.setattr(build_release, "ROOT", tmp_path)
    guide = tmp_path / "content/app/references/guide.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("New wording")
    wheel = tmp_path / "benchside.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("benchside/_content/app/references/guide.md", "Earlier wording")
    with pytest.raises(ValueError, match="guide.md"):
        build_release.verify_wheel(wheel)
    assert not (tmp_path / "plugins").exists()
