# safe‑zipper

**safe‑zipper** is a tiny Python utility that safely creates a zip archive of a directory.

## Features
- Robust error handling (invalid paths, permission errors, etc.)
- Idempotent creation – re‑running the command on the same input won’t produce duplicate archives unless the contents have changed.
- Clear naming: output file names are derived from the source directory with an optional timestamp to avoid collisions.

## Installation
```bash
# Clone the repo (or copy the single file) and ensure Python 3.8+ is installed.
git clone https://github.com/yourname/safe-zipper.git
cd safe-zipper
```

## Usage
```bash
python safe_zipper.py /path/to/source [output.zip]
```
- If `output.zip` is omitted, the tool generates `<source‑folder>_YYYYMMDD_HHMMSS.zip` in the current working directory.
- The command is safe to run multiple times; it will not overwrite an existing archive unless you explicitly specify the same output name.

## Example
```bash
python safe_zipper.py ./my_project
# => creates my_project_20240615_101532.zip
```

## License
MIT – see the repository for details.
