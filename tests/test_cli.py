from chunklab.__main__ import main


def test_cli_finds_the_right_file(tmp_path, capsys):
    (tmp_path / "kettle.txt").write_text("Kettle K1 manual\n\nWarranty\nIt has a 2-year warranty.", encoding="utf-8")
    (tmp_path / "fan.md").write_text("Fan F9 manual\n\nNoise\nIt runs at 30 dB.", encoding="utf-8")
    main(["How long is the Kettle K1 warranty?", "--docs", str(tmp_path), "--title", "-k", "1"])
    out = capsys.readouterr().out
    assert "2 files" in out and "kettle.txt" in out and "2-year warranty" in out
