"""Tests for chunkfile."""
import os
import sys
import tempfile
import io
import pytest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from chunkfile import split_by_lines, split_by_bytes, parse_size, human_size, main


class TestParseSize:
    def test_plain_number(self):
        assert parse_size("1024") == 1024

    def test_kilobytes(self):
        assert parse_size("500K") == 500 * 1024

    def test_megabytes(self):
        assert parse_size("2M") == 2 * 1024 * 1024

    def test_gigabytes(self):
        assert parse_size("1G") == 1024 * 1024 * 1024

    def test_lowercase(self):
        assert parse_size("10k") == 10 * 1024


class TestHumanSize:
    def test_bytes(self):
        assert human_size(999) == "999B"

    def test_kilobytes(self):
        assert human_size(1024) == "1.0K"

    def test_megabytes(self):
        assert human_size(1024 * 1024) == "1.0M"

    def test_gigabytes(self):
        assert human_size(1024 * 1024 * 1024) == "1.0G"


class TestSplitByLines:
    def test_even_split(self):
        lines = [f"line {i}\n" for i in range(10)]
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_lines(iter(lines), "test_", Path(d), 5, ".txt")
            assert total == 10
            assert len(chunks) == 2
            assert chunks[0][1] == 5
            assert chunks[1][1] == 5

    def test_remainder(self):
        lines = [f"line {i}\n" for i in range(7)]
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_lines(iter(lines), "out_", Path(d), 3, ".csv")
            assert total == 7
            assert len(chunks) == 3
            assert chunks[0][1] == 3
            assert chunks[1][1] == 3
            assert chunks[2][1] == 1

    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_lines(iter([]), "e_", Path(d), 100, ".txt")
            assert total == 0
            assert len(chunks) == 1

    def test_single_line_per_chunk(self):
        lines = ["a\n", "b\n", "c\n"]
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_lines(iter(lines), "s_", Path(d), 1, ".txt")
            assert total == 3
            assert len(chunks) == 3


class TestSplitByBytes:
    def test_even_split(self):
        data = b"X" * 100
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_bytes(io.BytesIO(data), "b_", Path(d), 50, ".bin")
            assert total == 100
            assert len(chunks) == 2
            assert chunks[0][2] == 50
            assert chunks[1][2] == 50

    def test_remainder(self):
        data = b"A" * 120
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_bytes(io.BytesIO(data), "r_", Path(d), 100, ".dat")
            assert total == 120
            assert len(chunks) == 2
            assert chunks[0][2] == 100
            assert chunks[1][2] == 20

    def test_uneven_split(self):
        data = b"Z" * 250
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_bytes(io.BytesIO(data), "z_", Path(d), 100, ".bin")
            assert total == 250
            assert len(chunks) == 3
            assert chunks[0][2] == 100
            assert chunks[1][2] == 100
            assert chunks[2][2] == 50

    def test_smaller_than_limit(self):
        data = b"tiny"
        with tempfile.TemporaryDirectory() as d:
            chunks, total = split_by_bytes(io.BytesIO(data), "t_", Path(d), 1024, ".bin")
            assert total == 4
            assert len(chunks) == 1


class TestMain:
    def test_lines_mode(self, tmp_path, capsys):
        input_file = tmp_path / "input.txt"
        input_file.write_text("\n".join(f"row {i}" for i in range(20)) + "\n")
        out_dir = tmp_path / "out"

        sys.argv = ["chunkfile", str(input_file), "--lines", "7", "--output-dir", str(out_dir)]
        main()

        captured = capsys.readouterr()
        assert "Chunks created:  3" in captured.out
        files = sorted(out_dir.iterdir())
        assert len(files) == 3

    def test_bytes_mode(self, tmp_path, capsys):
        input_file = tmp_path / "data.bin"
        input_file.write_bytes(b"Z" * 2048)
        out_dir = tmp_path / "out"

        sys.argv = ["chunkfile", str(input_file), "--bytes", "1K", "--output-dir", str(out_dir)]
        main()

        captured = capsys.readouterr()
        assert "Chunks created:  2" in captured.out
        files = sorted(out_dir.iterdir())
        assert len(files) == 2

    def test_missing_input(self):
        sys.argv = ["chunkfile", "nonexistent.txt", "--lines", "10"]
        with pytest.raises(SystemExit):
            main()
