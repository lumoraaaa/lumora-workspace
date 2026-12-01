#!/usr/bin/env python3
"""Check processed files, provenance, hashes, duplicates and album counts."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import imagehash
from PIL import Image

ROOT = Path(__file__).resolve().parent
manifest_file = ROOT / "data" / "manifest.json"
if not manifest_file.exists():
    sys.exit("No manifest. Run fetch.py first.")
items = json.loads(manifest_file.read_text())["images"]
errors = []
ids = set()
hashes = []
for item in items:
    if item["id"] in ids:
        errors.append(f"duplicate ID: {item['id']}")
    ids.add(item["id"])
    if not all(item.get(key) for key in ("category", "album_id", "source_url", "source_page_url", "author", "license", "license_url", "content_hash")):
        errors.append(f"missing provenance: {item['id']}")
    for other_id, other_hash in hashes:
        if imagehash.hex_to_hash(item["perceptual_hash"]) - other_hash <= 5:
            errors.append(f"near duplicate: {item['id']} / {other_id}")
    hashes.append((item["id"], imagehash.hex_to_hash(item["perceptual_hash"])))
    for name, relative in item["variants"].items():
        path = ROOT / relative
        if not path.is_file():
            errors.append(f"missing {name}: {item['id']}")
            continue
        try:
            with Image.open(path) as image:
                image.verify()
        except OSError:
            errors.append(f"corrupt {name}: {item['id']}")
    raw = ROOT / "data" / "raw" / f"{item['id']}.bin"
    if not raw.exists() or hashlib.sha256(raw.read_bytes()).hexdigest() != item["content_hash"]:
        errors.append(f"original hash mismatch: {item['id']}")
print("Albums:", dict(Counter(item["album_id"] for item in items)))
print("Categories:", dict(Counter(item["category"] for item in items)))
print("Original bytes:", sum(item["original_bytes"] for item in items))
print("Optimized bytes (all variants):", sum(item["optimized_bytes"] for item in items))
print("Errors:", len(errors))
for error in errors[:50]:
    print(" -", error)
sys.exit(bool(errors))
