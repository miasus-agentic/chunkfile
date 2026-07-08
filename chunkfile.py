#!/usr/bin/env python3
"""chunkfile - Split files into numbered chunks by line count or byte size.

Usage:
    python chunkfile.py input.txt --lines 1000
    python chunkfile.py data.csv --lines 500 --prefix batch_
    python chunkfile.py blob.bin --bytes 1M --output-dir ./chunks/
    cat file.txt | python chunkfile.py - --lines 200

Supports:
    - Split by line count (--lines N)
    - Split by byte size (--bytes N[K|M|G])
    - Stdin input via "-"
    - Custom output prefix and directory
    - Summary report with chunk sizes
"""

import argparse
import os
import sys
from pathlib import Path

SIZE_UNITS = {"K": 1024, "M": 1024**2, "G": 1024**3}


def parse_size(s: str) -> int:
    """Parse human-readable size like '1M', '500K', '1024' into bytes."""
    s = s.strip().upper()
    if s[-1] in SIZE_UNITS:
        return int(s[:-1]) * SIZE_UNITS[s[-1]]
    return int(s)


def human_size(n: int) -> str:
    """Format byte count into human-readable string."""
    if n < 1024:
        return f"{n}B"
    elif n < 1024**2:
        return f"{n / 1024:.1f}K"
    elif n < 1024**3:
        return f"{n / 1024**2:.1f}M"
    return f"{n / 1024**3:.1f}G"


def split_by_lines(source, prefix: str, out_dir: Path, line_count: int, suffix: str):
    """Split input into files with at most `line_count` lines each."""
    chunk_idx = 1
    chunks = []
    out_path = out_dir / f"{prefix}{chunk_idx:04d}{suffix}"
    out_file = open(out_path, "w", encoding="utf-8", newline="")
    written = 0
    total_lines = 0

    for line in source:
        if written >= line_count:
            out_file.close()
            size = out_path.stat().st_size
            chunks.append((str(out_path), written, size))
            chunk_idx += 1
            out_path = out_dir / f"{prefix}{chunk_idx:04d}{suffix}"
            out_file = open(out_path, "w", encoding="utf-8", newline="")
            written = 0
        out_file.write(line)
        written += 1
        total_lines += 1

    out_file.close()
    size = out_path.stat().st_size
    chunks.append((str(out_path), written, size))
    return chunks, total_lines


def split_by_bytes(source, prefix: str, out_dir: Path, byte_limit: int, suffix: str):
    """Split input into files with at most `byte_limit` bytes each."""
    chunk_idx = 1
    chunks = []
    total_bytes = 0
    current_chunk = bytearray()

    while True:
        remaining = byte_limit - len(current_chunk)
        if remaining <= 0:
            break
        data = source.read(min(remaining, 65536))
        if not data:
            break
        if isinstance(data, str):
            data = data.encode("utf-8")
        current_chunk.extend(data)

        if len(current_chunk) >= byte_limit:
            out_path = out_dir / f"{prefix}{chunk_idx:04d}{suffix}"
            out_path.write_bytes(bytes(current_chunk))
            size = out_path.stat().st_size
            chunks.append((str(out_path), None, size))
            total_bytes += len(current_chunk)
            chunk_idx += 1
            current_chunk = bytearray()

    # Write remaining data
    if current_chunk:
        out_path = out_dir / f"{prefix}{chunk_idx:04d}{suffix}"
        out_path.write_bytes(bytes(current_chunk))
        size = out_path.stat().st_size
        chunks.append((str(out_path), None, size))
        total_bytes += len(current_chunk)
    elif not chunks:
        # Empty input
        out_path = out_dir / f"{prefix}{chunk_idx:04d}{suffix}"
        out_path.write_bytes(b"")
        chunks.append((str(out_path), 0, 0))

    return chunks, total_bytes


def main():
    parser = argparse.ArgumentParser(
        prog="chunkfile",
        description="Split files into numbered chunks by line count or byte size.",
    )
    parser.add_argument("input", help='Input file path, or "-" for stdin')
    parser.add_argument(
        "-l", "--lines", type=int, help="Maximum lines per chunk"
    )
    parser.add_argument(
        "-b", "--bytes", type=str, help="Max bytes per chunk (e.g. 1M, 500K)"
    )
    parser.add_argument(
        "-p", "--prefix", default="chunk_", help="Output filename prefix (default: chunk_)"
    )
    parser.add_argument(
        "-d", "--output-dir", default=".", help="Output directory (default: current dir)"
    )
    parser.add_argument(
        "-s", "--suffix", default=".txt", help="Output file extension (default: .txt)"
    )
    args = parser.parse_args()

    if not args.lines and not args.bytes:
        parser.error("Specify --lines N or --bytes N[K|M|G]")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    use_stdin = args.input == "-"
    if use_stdin:
        source_text = sys.stdin
        source_bin = sys.stdin.buffer
        input_name = "<stdin>"
    else:
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"Error: file not found: {args.input}", file=sys.stderr)
            sys.exit(1)
        input_name = input_path.name
        source_text = open(input_path, "r", encoding="utf-8", newline="")
        source_bin = open(input_path, "rb")

    print(f"chunkfile: splitting '{input_name}' into {out_dir}/")

    if args.lines:
        chunks, total = split_by_lines(source_text, args.prefix, out_dir, args.lines, args.suffix)
        unit_label = "lines"
    else:
        byte_limit = parse_size(args.bytes)
        chunks, total = split_by_bytes(source_bin, args.prefix, out_dir, byte_limit, args.suffix)
        unit_label = "bytes"

    if not use_stdin:
        source_text.close()
        source_bin.close()

    # Summary
    total_size = sum(c[2] for c in chunks)
    print(f"\n{'─' * 60}")
    print(f"  Total {unit_label}: {total:,}")
    print(f"  Total size:      {human_size(total_size)}")
    print(f"  Chunks created:  {len(chunks)}")
    print(f"{'─' * 60}")
    for name, lines, size in chunks:
        basename = os.path.basename(name)
        if lines is not None:
            print(f"  {basename:<30s}  {lines:>8,} lines  {human_size(size):>8s}")
        else:
            print(f"  {basename:<30s}  {human_size(size):>16s}")
    print(f"{'─' * 60}")
    print("Done.")


if __name__ == "__main__":
    main()
