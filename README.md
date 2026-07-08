# chunkfile

A fast, zero-dependency CLI to split large files into numbered chunks — by line count or byte size.

## Install

```bash
pip install chunkfile
# or just copy chunkfile.py — no dependencies
```

## Usage

```bash
# Split CSV into 1000-line batches
chunkfile data.csv --lines 1000

# Split binary file into 1MB pieces
chunkfile backup.tar --bytes 1M

# Custom prefix and output dir
chunkfile logs.txt --lines 500 --prefix batch_ --output-dir ./chunks/

# Pipe from stdin
cat huge.json | chunkfile - --lines 10000 --suffix .json
```

## Options

| Flag | Description | Default |
|---|---|---|
| `--lines N` | Max lines per chunk | — |
| `--bytes N[K\|M\|G]` | Max bytes per chunk | — |
| `--prefix` | Filename prefix | `chunk_` |
| `--output-dir` | Output directory | `.` |
| `--suffix` | File extension | `.txt` |

Specify either `--lines` or `--bytes` (required).

## Examples

```bash
# Generate test data
seq 10000 > numbers.txt

# Split into files of 2000 lines each
chunkfile numbers.txt --lines 2000 --prefix part_
```

Output:
```
chunkfile: splitting 'numbers.txt' into ./
────────────────────────────────────────────────────────────
  Total lines: 10,000
  Total size:      48.9K
  Chunks created:  5
────────────────────────────────────────────────────────────
  part_0001.txt                       2,000 lines      9.8K
  part_0002.txt                       2,000 lines      9.8K
  part_0003.txt                       2,000 lines      9.8K
  part_0004.txt                       2,000 lines      9.8K
  part_0005.txt                       2,000 lines      9.8K
────────────────────────────────────────────────────────────
Done.
```

## Why?

- **Batch processing**: Split huge CSVs for parallel upload
- **Data import limits**: Break data dumps into DB-friendly sizes
- **Email/file size limits**: Split attachments that exceed limits
- **Log rotation**: Chunk massive log files for analysis
- **Zero dependencies**: Pure Python stdlib, works everywhere

## Tests

```bash
pip install pytest
pytest tests/ -v
```

## License

MIT
