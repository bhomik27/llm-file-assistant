"""Tests for fs_tools.py. Run with: python test_fs_tools.py"""
import shutil
from pathlib import Path

from fs_tools import list_files, read_file, search_in_file, write_file


def test_read_file_formats():
    for name in ("resume_john_doe.pdf", "resume_priya_sharma.docx", "resume_amit_verma.txt"):
        r = read_file(f"resumes/{name}")
        assert r["success"], f"{name} failed: {r}"
        assert len(r["content"]) > 0, f"{name} returned empty content"
        assert r["metadata"]["filename"] == name


def test_read_file_errors():
    assert read_file("resumes/nope.pdf")["success"] is False
    # unsupported type: create a temp .jpg and try to read it
    tmp = Path("output/tmp_test.jpg")
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_bytes(b"fake")
    r = read_file(str(tmp))
    assert r["success"] is False and "Unsupported" in r["error"]
    tmp.unlink()


def test_list_files():
    assert len(list_files("resumes")) == 8
    assert len(list_files("resumes", ".pdf")) == 3
    assert len(list_files("resumes", "PDF")) == 3      # case and missing dot
    assert len(list_files("resumes", "docx")) == 2
    bad = list_files("no_such_dir")
    assert bad[0]["success"] is False


def test_write_file():
    target = Path("output/test_dir/nested/a.txt")
    if target.parent.parent.exists():
        shutil.rmtree(target.parent.parent)
    r = write_file(str(target), "hello")
    assert r["success"] and target.read_text(encoding="utf-8") == "hello"
    assert r["bytes_written"] == 5
    shutil.rmtree("output/test_dir")


def test_search_case_insensitive():
    lower = search_in_file("resumes/resume_rahul_mehta.txt", "python")
    upper = search_in_file("resumes/resume_rahul_mehta.txt", "PYTHON")
    assert lower["success"] and lower["match_count"] == upper["match_count"] == 2
    assert "python" in lower["matches"][0]["context"].lower()


def test_search_no_match_and_errors():
    r = search_in_file("resumes/resume_amit_verma.txt", "python")
    assert r["success"] is True and r["match_count"] == 0
    assert search_in_file("resumes/resume_amit_verma.txt", "")["success"] is False
    assert search_in_file("resumes/nope.txt", "python")["success"] is False


def test_python_resume_count():
    hits = [f["name"] for f in list_files("resumes")
            if search_in_file(f"resumes/{f['name']}", "python")["match_count"] > 0]
    assert len(hits) == 4, f"expected 4 Python resumes, got {len(hits)}: {hits}"


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS  {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")