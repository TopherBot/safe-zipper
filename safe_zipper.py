#!/usr/bin/env python3
"""safe_zipper.py
A tiny utility that creates a zip archive of a directory with robust error handling
and idempotent behavior.

Usage:
    python safe_zipper.py <source_dir> [output_zip]

If <output_zip> is omitted, the archive name is generated as
    <source_dir_name>_YYYYMMDD_HHMMSS.zip
"""

import argparse
import os
import sys
import shutil
import datetime
import hashlib
from pathlib import Path

def compute_dir_hash(path: Path) -> str:
    """Compute a deterministic hash for the contents of *path*.
    This is used to decide if an existing archive is up‑to‑date.
    """
    hash_obj = hashlib.sha256()
    for root, _, files in os.walk(path):
        for fname in sorted(files):
            fpath = Path(root) / fname
            # Include relative path and file size in the hash
            rel_path = fpath.relative_to(path).as_posix()
            hash_obj.update(rel_path.encode())
            try:
                hash_obj.update(str(fpath.stat().st_size).encode())
            except OSError:
                # Skip files we cannot stat – they will cause an error later
                continue
    return hash_obj.hexdigest()

def generate_default_name(src: Path) -> str:
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{src.name}_{timestamp}.zip"

def archive_exists_and_up_to_date(src: Path, out_zip: Path) -> bool:
    """Return True if *out_zip* exists and represents the current state of *src*.
    This function compares a stored hash (if present) with the current directory hash.
    """
    hash_file = out_zip.with_suffix('.hash')
    if not out_zip.is_file() or not hash_file.is_file():
        return False
    try:
        with open(hash_file, 'r') as hf:
            stored_hash = hf.read().strip()
    except OSError:
        return False
    current_hash = compute_dir_hash(src)
    return stored_hash == current_hash

def write_hash_file(out_zip: Path, dir_hash: str) -> None:
    hash_path = out_zip.with_suffix('.hash')
    try:
        with open(hash_path, 'w') as hf:
            hf.write(dir_hash)
    except OSError as e:
        print(f"[WARN] Could not write hash file '{hash_path}': {e}", file=sys.stderr)

def create_archive(src: Path, out_zip: Path) -> None:
    """Create a zip archive of *src* at *out_zip*.
    Handles errors and writes a companion .hash file for idempotence checks.
    """
    try:
        if not src.is_dir():
            raise NotADirectoryError(f"Source path '{src}' is not a directory.")
    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)

    # Compute hash before archiving (fast, no side‑effects)
    dir_hash = compute_dir_hash(src)

    # If existing archive is up‑to‑date, skip creation
    if archive_exists_and_up_to_date(src, out_zip):
        print(f"[INFO] Archive '{out_zip}' is already up‑to‑date. Skipping.")
        return

    # Ensure the parent directory for the archive exists
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    # Use shutil.make_archive which expects a base name without extension
    base_name = out_zip.with_suffix('')
    try:
        # shutil.make_archive returns the full path of the created archive
        created_path = shutil.make_archive(str(base_name), 'zip', root_dir=str(src))
        # It always creates <base_name>.zip; rename if the user provided a different extension
        if Path(created_path) != out_zip:
            Path(created_path).replace(out_zip)
        print(f"[SUCCESS] Created archive: {out_zip}")
        write_hash_file(out_zip, dir_hash)
    except Exception as e:
        print(f"[ERROR] Failed to create archive: {e}", file=sys.stderr)
        sys.exit(1)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Create a zip archive of a directory with robust error handling.')
    parser.add_argument('source', type=str, help='Path to the source directory to archive')
    parser.add_argument('output', type=str, nargs='?', help='Path to the output zip file (optional)')
    return parser.parse_args()

def main():
    args = parse_args()
    src_path = Path(args.source).resolve()
    if args.output:
        out_path = Path(args.output).resolve()
        if out_path.suffix.lower() != '.zip':
            out_path = out_path.with_suffix('.zip')
    else:
        out_path = Path.cwd() / generate_default_name(src_path)
    create_archive(src_path, out_path)

if __name__ == '__main__':
    main()
