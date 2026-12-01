#!/usr/bin/env python3
"""Collect licensed photo sets for a local Lumora demo, without scraping blocked sites."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import cv2
import imagehash
import numpy as np
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageOps, UnidentifiedImageError
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
API = "https://api.openverse.org/v1/images/"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "LumoraEducationalImageCollector/0.1 (local demo; license review)"
ALLOWED_LICENSES = {"by", "by-sa", "cc0", "pdm", "CC BY 2.0", "CC BY 3.0", "CC BY 4.0", "CC BY-SA 3.0", "CC BY-SA 4.0", "CC0", "Public domain"}
MAX_BYTES = 35 * 1024 * 1024


def session() -> requests.Session:
    client = requests.Session()
    client.headers["User-Agent"] = USER_AGENT
    retry = Retry(total=3, backoff_factor=0.8, status_forcelist=[429, 500, 502, 503, 504])
    client.mount("https://", HTTPAdapter(max_retries=retry))
    return client


class HostRate:
    def __init__(self, seconds: float):
        self.seconds = seconds
        self.lock = threading.Lock()
        self.next_at: dict[str, float] = {}

    def wait(self, url: str) -> None:
        host = urlparse(url).netloc
        with self.lock:
            now = time.monotonic()
            wait = max(0, self.next_at.get(host, now) - now)
            self.next_at[host] = now + wait + self.seconds
        if wait:
            time.sleep(wait)


RATE = HostRate(0.65)
ROBOTS: dict[str, RobotFileParser] = {}


def robot_allows(url: str) -> bool:
    parsed = urlparse(url)
    host = f"{parsed.scheme}://{parsed.netloc}"
    if host not in ROBOTS:
        parser = RobotFileParser()
        parser.set_url(host + "/robots.txt")
        try:
            parser.read()
        except Exception:
            return False
        ROBOTS[host] = parser
    return ROBOTS[host].can_fetch(USER_AGENT, url)


def get_json(url: str, params: dict) -> dict:
    RATE.wait(url)
    response = session().get(url, params=params, timeout=(8, 25))
    response.raise_for_status()
    return response.json()


def clean_html(value: str) -> str:
    return BeautifulSoup(unescape(value), "html.parser").get_text(" ", strip=True)


def photo_id(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()[:20]


def openverse_rows(source: dict, cache: dict[str, list[dict]]) -> list[dict]:
    query = source["query"]
    if query not in cache:
        rows: list[dict] = []
        for page in range(1, 21):
            payload = get_json(API, {"q": query, "license": "by,by-sa,cc0", "page_size": 20, "page": page})
            rows.extend(payload.get("results", []))
            if page >= payload.get("page_count", 0) or len(rows) >= 400:
                break
        cache[query] = rows
    pattern = re.compile(source.get("title_pattern", ".*"), re.I)
    results = []
    for row in cache[query]:
        if row.get("creator") != source.get("creator") or row.get("source") != source.get("source"):
            continue
        if not pattern.search(row.get("title") or "") or row.get("license") not in ALLOWED_LICENSES:
            continue
        if row.get("mature") or not row.get("url") or not row.get("foreign_landing_url"):
            continue
        results.append({
            "id": photo_id(row["foreign_landing_url"]),
            "source_id": source["id"],
            "category": source["category"],
            "album_id": source["album_id"],
            "album_title": source["album_title"],
            "source_album_url": source["album_url"],
            "source_url": row["url"],
            "source_page_url": row["foreign_landing_url"],
            "author": row["creator"],
            "license": f"CC {row['license'].upper()} {row.get('license_version') or ''}".strip(),
            "license_url": row.get("license_url"),
            "original_width": row.get("width"),
            "original_height": row.get("height"),
            "alt": source["alt"],
            "min_short_edge": source["min_short_edge"],
            "title": row.get("title") or source["album_title"],
        })
    return sorted(results, key=lambda item: item["title"])[: source["max_items"]]


def commons_rows(source: dict) -> list[dict]:
    payload = get_json(COMMONS_API, {
        "action": "query", "format": "json", "titles": "|".join(source["titles"]),
        "prop": "imageinfo", "iiprop": "url|size|extmetadata",
    })
    results = []
    for page in payload.get("query", {}).get("pages", {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        license_name = meta.get("LicenseShortName", {}).get("value", "")
        if license_name not in ALLOWED_LICENSES or not info.get("url"):
            continue
        source_page = info.get("descriptionurl")
        results.append({
            "id": photo_id(source_page), "source_id": source["id"],
            "category": source["category"], "album_id": source["album_id"],
            "album_title": source["album_title"], "source_album_url": source["album_url"],
            "source_url": info["url"], "source_page_url": source_page,
            "author": clean_html(meta.get("Artist", {}).get("value", "Unknown")),
            "license": license_name,
            "license_url": meta.get("LicenseUrl", {}).get("value"),
            "original_width": info.get("width"), "original_height": info.get("height"),
            "alt": source["alt"], "min_short_edge": source["min_short_edge"],
            "title": page["title"].removeprefix("File:"),
        })
    return sorted(results, key=lambda item: item["title"])[: source["max_items"]]


def pexels_curated_rows(source: dict) -> list[dict]:
    """Hand-reviewed Pexels photo pages; only the open image CDN is fetched."""
    results = []
    for item in source["items"]:
        page = item["page_url"]
        photo_number = str(item["photo_number"])
        if not page.startswith("https://www.pexels.com/photo/") or not page.rstrip("/").endswith("-" + photo_number):
            raise ValueError(f"Invalid Pexels source page: {page}")
        results.append({
            "id": photo_id(page), "source_id": source["id"],
            "category": item["category"], "album_id": "package-covers",
            "album_title": "Ảnh bìa gói chụp",
            "source_album_url": page,
            "source_url": f"https://images.pexels.com/photos/{photo_number}/pexels-photo-{photo_number}.jpeg?auto=compress&cs=tinysrgb&w=1600",
            "source_page_url": page, "author": item["author"],
            "license": "Pexels License",
            "license_url": "https://www.pexels.com/license/",
            "original_width": None, "original_height": None,
            "alt": item["alt"], "min_short_edge": 650,
            "title": item["title"],
        })
    return results


def html_rows(source: dict) -> list[dict]:
    """Only explicitly authorized album pages may use HTML discovery."""
    if not source.get("permission_url") or source.get("license") not in ALLOWED_LICENSES:
        raise ValueError(f"{source['id']}: permission_url and permitted license required")
    url = source["album_url"]
    if not robot_allows(url):
        raise ValueError(f"robots.txt disallows {url}")
    RATE.wait(url)
    response = session().get(url, timeout=(8, 25))
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    urls: set[str] = set()
    for image in soup.select("img, source"):
        for key in ("src", "data-src", "data-lazy-src", "srcset", "data-srcset"):
            value = image.get(key)
            if not value:
                continue
            candidates = value.split(",") if "srcset" in key else [value]
            for candidate in candidates:
                target = urljoin(url, candidate.strip().split()[0])
                if target.startswith("https://"):
                    urls.add(target)
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            objects = json.loads(script.string or "null")
        except json.JSONDecodeError:
            continue
        def visit(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    if key in {"contentUrl", "image"} and isinstance(item, str) and item.startswith("https://"):
                        urls.add(item)
                    else:
                        visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)
        visit(objects)
    return [{
        "id": photo_id(image_url), "source_id": source["id"], "category": source["category"],
        "album_id": source["album_id"], "album_title": source["album_title"],
        "source_album_url": url, "source_url": image_url, "source_page_url": url,
        "author": source["author"], "license": source["license"],
        "license_url": source["permission_url"], "original_width": None,
        "original_height": None, "alt": source["alt"],
        "min_short_edge": source.get("min_short_edge", 1000), "title": source["album_title"],
    } for image_url in sorted(urls)[: source["max_items"]]]


def discover(sources: list[dict], refresh: bool) -> list[dict]:
    cache_file = DATA / "candidates.json"
    if cache_file.exists() and not refresh:
        cached = json.loads(cache_file.read_text())
        selected = {source["id"] for source in sources}
        if selected.issubset(set(cached.get("sources", []))):
            return [item for item in cached["items"] if item["source_id"] in selected]
    query_cache: dict[str, list[dict]] = {}
    items = []
    for source in sources:
        try:
            if source["kind"] == "openverse":
                rows = openverse_rows(source, query_cache)
            elif source["kind"] == "commons_files":
                rows = commons_rows(source)
            elif source["kind"] == "pexels_curated":
                rows = pexels_curated_rows(source)
            elif source["kind"] == "authorized_html":
                rows = html_rows(source)
            else:
                raise ValueError(f"Unknown source type: {source['kind']}")
            items.extend(rows)
            print(f"[discover] {source['id']}: {len(rows)} candidates", flush=True)
        except (requests.RequestException, ValueError) as error:
            print(f"[skip] {source['id']}: {error}", flush=True)
    DATA.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps({"sources": [s["id"] for s in sources], "items": items}, ensure_ascii=False, indent=2))
    return items


def download(candidate: dict) -> tuple[dict, Path | None, str | None]:
    url = candidate["source_url"]
    if not robot_allows(url):
        return candidate, None, "robots.txt disallows image URL"
    raw = DATA / "raw" / f"{candidate['id']}.bin"
    if raw.exists():
        return candidate, raw, None
    try:
        RATE.wait(url)
        with session().get(url, timeout=(8, 35), stream=True) as response:
            response.raise_for_status()
            if int(response.headers.get("Content-Length") or 0) > MAX_BYTES:
                return candidate, None, "file too large"
            raw.parent.mkdir(parents=True, exist_ok=True)
            temp = raw.with_suffix(".part")
            size = 0
            with temp.open("wb") as out:
                for chunk in response.iter_content(128 * 1024):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        temp.unlink(missing_ok=True)
                        return candidate, None, "file too large"
                    out.write(chunk)
            temp.replace(raw)
        return candidate, raw, None
    except (requests.RequestException, OSError) as error:
        return candidate, None, str(error)[:160]


def watermark_hint(image: Image.Image) -> bool:
    """OCR catches text watermarks; human review is still required for logos."""
    if not shutil.which("tesseract"):
        return False
    sample = image.copy()
    sample.thumbnail((1200, 1200))
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".png") as temp:
        sample.save(temp.name)
        try:
            result = subprocess.run(
                ["tesseract", temp.name, "stdout", "tsv"],
                capture_output=True, text=True, timeout=12, check=False,
            )
        except subprocess.TimeoutExpired:
            return False
    for line in result.stdout.splitlines()[1:]:
        cells = line.split("\t")
        if len(cells) < 12:
            continue
        word = cells[11].strip().lower()
        try:
            x, y = int(cells[6]), int(cells[7])
            confidence = float(cells[10])
        except ValueError:
            continue
        edge = x < sample.width * 0.18 or x > sample.width * 0.72 or y < sample.height * 0.12 or y > sample.height * 0.8
        if edge and confidence > 25 and re.search(r"www\.|\.com|\.vn|studio|photo|©", word):
            return True
    return False


def process(candidate: dict, raw: Path, existing_hashes: list[imagehash.ImageHash]) -> tuple[dict | None, str | None]:
    data = raw.read_bytes()
    if candidate.get("expected_sha256") and hashlib.sha256(data).hexdigest() != candidate["expected_sha256"]:
        return None, "source file changed from reviewed version"
    try:
        image = Image.open(io.BytesIO(data))
        image.verify()
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        return None, "invalid image"
    width, height = image.size
    if min(width, height) < candidate["min_short_edge"]:
        return None, f"short edge {min(width, height)} < {candidate['min_short_edge']}"
    small = image.copy()
    small.thumbnail((1000, 1000))
    gray = cv2.cvtColor(np.asarray(small), cv2.COLOR_RGB2GRAY)
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    if brightness < 24 or brightness > 247 or contrast < 17 or sharpness < 20:
        return None, f"poor quality: brightness={brightness:.0f}, contrast={contrast:.0f}, sharpness={sharpness:.0f}"
    if watermark_hint(image):
        return None, "possible text watermark"
    perceptual = imagehash.phash(small)
    if any(perceptual - other <= 5 for other in existing_hashes):
        return None, "duplicate or near duplicate"
    existing_hashes.append(perceptual)
    item_dir = DATA / "processed" / candidate["id"]
    item_dir.mkdir(parents=True, exist_ok=True)
    variants = {}
    for name, max_edge in (("thumbnail", 400), ("medium", 1000), ("large", 1920)):
        variant = image.copy()
        variant.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        path = item_dir / f"{name}.webp"
        variant.save(path, "WEBP", quality=84, method=6)
        variants[name] = str(path.relative_to(ROOT))
    dominant = image.resize((1, 1)).getpixel((0, 0))
    score = min(100, round(35 + min(sharpness / 15, 25) + min(contrast / 4, 20) + min(min(width, height) / 150, 20)))
    return {**{k: v for k, v in candidate.items() if k != "min_short_edge"},
        "width": width, "height": height, "quality_score": score,
        "quality_metrics": {"brightness": round(brightness, 1), "contrast": round(contrast, 1), "sharpness": round(sharpness, 1)},
        "dominant_color": "#%02x%02x%02x" % dominant,
        "content_hash": hashlib.sha256(data).hexdigest(), "perceptual_hash": str(perceptual),
        "original_bytes": len(data), "variants": variants,
        "optimized_bytes": sum((ROOT / path).stat().st_size for path in variants.values()),
    }, None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discover", action="store_true", help="List cached candidates; add --refresh for fresh metadata")
    parser.add_argument("--all", action="store_true", help="Process all available candidates")
    parser.add_argument("--selected", action="store_true", help="Recreate the manually reviewed collection from curated-manifest.json")
    parser.add_argument("--category", help="Only this category")
    parser.add_argument("--source", help="Only this source ID")
    parser.add_argument("--limit", type=int, default=0, help="Maximum new photos")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    if not args.discover and not args.all and not args.selected and not args.category and not args.source:
        parser.error("Choose --discover, --all, --selected, --category or --source")
    if args.selected:
        candidates = json.loads((ROOT / "curated-manifest.json").read_text())["images"]
        candidates = [item for item in candidates if (not args.category or item["category"] == args.category) and (not args.source or item["source_id"] == args.source)]
    else:
        sources = json.loads((ROOT / "sources.json").read_text())
        sources = [s for s in sources if (not args.category or s["category"] == args.category) and (not args.source or s["id"] == args.source)]
        if not sources:
            parser.error("No matching source")
        candidates = discover(sources, args.refresh)
    print(f"[discover] total: {len(candidates)}", flush=True)
    if args.discover or args.dry_run:
        return
    manifest_file = DATA / "manifest.json"
    manifest = json.loads(manifest_file.read_text()) if manifest_file.exists() else {"version": 1, "images": []}
    excluded_file = DATA / "exclusions.json"
    excluded = set(json.loads(excluded_file.read_text())) if excluded_file.exists() else set()
    if excluded:
        manifest["images"] = [item for item in manifest["images"] if item["id"] not in excluded]
        manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    known = {item["id"] for item in manifest["images"]}
    rejected = json.loads((DATA / "rejected.json").read_text()) if (DATA / "rejected.json").exists() else {}
    pending = [item for item in candidates if item["id"] not in known | excluded | rejected.keys()]
    if args.limit:
        pending = pending[: args.limit]
    hashes = [imagehash.hex_to_hash(item["perceptual_hash"]) for item in manifest["images"]]
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(download, item) for item in pending]
        for index, future in enumerate(as_completed(futures), 1):
            item, raw, error = future.result()
            if raw is not None:
                result, error = process(item, raw, hashes)
                if result is not None:
                    manifest["images"].append(result)
                    print(f"[{index}/{len(pending)}] accepted {item['album_id']} {item['title']}", flush=True)
                else:
                    rejected[item["id"]] = error
            if error:
                if raw is not None or error in {"robots.txt disallows image URL", "file too large"}:
                    rejected[item["id"]] = error
                print(f"[{index}/{len(pending)}] skip {item['title']}: {error}", flush=True)
            manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
            (DATA / "rejected.json").write_text(json.dumps(rejected, ensure_ascii=False, indent=2))
    print(f"[done] {len(manifest['images'])} accepted, {len(rejected)} rejected", flush=True)


if __name__ == "__main__":
    main()
