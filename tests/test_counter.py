from locstat.counter import count_project


def test_counts_and_excludes(tmp_path):
    (tmp_path / "a.py").write_text("# comment\nx = 1\n\ny = 2\n")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "skip.js").write_text("// skip\n")
    (tmp_path / "custom_skip").mkdir()
    (tmp_path / "custom_skip" / "b.py").write_text("z = 1\n")

    files = count_project(tmp_path, extra_excludes={"custom_skip"})
    assert len(files) == 1

    f = files[0]
    assert f.total == 4
    assert f.code == 2
    assert f.comment == 1
    assert f.blank == 1
