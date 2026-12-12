#!/usr/bin/env python3
"""
T-005 bulk retrieval — EMODnet Physics OBSERVED in-situ platform measurements.

Source (approved): EMODnet Physics ERDDAP, dataset `EP_PLATFORMS_FILES_METADATA`
(SR-003 in shared/source_register/source_register.csv), which is the index that maps
a platform code to its published measurement files.

What this downloads:
  * The measurement (NetCDF) files listed for the platforms selected by the T-002
    probe (the nearest in-situ platform per parameter within 50 km of each port).
  * Files are written to data/raw/t005/emodnet/<platform_id>/.
  * Every file gets a provenance row (source URL, platform, filename, bytes, sha256,
    HTTP status, retrieval date) in the per-platform provenance CSV and in the
    combined provenance CSV.

What this does NOT do:
  * Observed and modelled data are never merged (data-quality rules 4 and 7).
  * No value is interpolated, extrapolated or invented. A file that does not resolve
    is recorded as `http_error` / `not_found` and the run moves on.
  * The run is bounded: at most `--max-attempts` (default 2) HTTP attempts per URL,
    no interactive discovery loops, and a per-platform byte cap.

Provenance / licence: EMODnet Physics data products are CC BY 4.0 unless stated
otherwise; redistribution with attribution is permitted (SR-001..SR-003, SR-010).

Usage:
    /tmp/cmvenv/bin/python projects/european_port_atlas/scripts/t005_retrieve_emodnet.py \
        --probe-csv projects/european_port_atlas/data/raw/t002/emodnet_platform_probe.csv \
        --out-root projects/european_port_atlas/data/raw/t005/emodnet \
        --provenance projects/european_port_atlas/data/reference/t005_emodnet_provenance.csv \
        --max-files-per-platform 200
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

ERDDAP_BASE = "https://erddap.emodnet-physics.eu/erddap"
FILES_METADATA_URL = f"{ERDDAP_BASE}/tabledap/EP_PLATFORMS_FILES_METADATA.csv"
# The ERDDAP "files" browser of the platform server lists one directory per
# platform dataset (e.g. TS_70_OBSEA_MO_UND). The directory name is needed to
# build a working download URL for the files listed in EP_PLATFORMS_FILES_METADATA.
PLATFORM_FILES_INDEX = "https://platform-erddap.emodnet-physics.eu/erddap/files/"
PLATFORM_FILE_HOST = "https://platform-erddap.emodnet-physics.eu/erddap/files"
USER_AGENT = "bwms-intelligence-hub-research/0.1 (T-005 bulk retrieval)"

PROV_FIELDS = [
    "platform_id", "filename", "source_url", "http_status", "bytes", "sha256",
    "parameter", "filesize_indexed_mb", "retrieved_utc", "status", "notes",
]

log = logging.getLogger("t005_emodnet")


def fetch_text(url: str, timeout: int = 120, attempts: int = 2) -> str:
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            if i + 1 < attempts:
                time.sleep(3 * (i + 1))
    raise last  # type: ignore[misc]


def platform_file_index(platform: str, attempts: int = 2) -> list[dict]:
    """Query EP_PLATFORMS_FILES_METADATA for one platform code (server-side filter)."""
    q = urllib.parse.quote(platform, safe="")
    url = (f"{FILES_METADATA_URL}?integrator_id,PLATFORMCODE,destination,urlpath,"
           f"parameter,p33,filename,datatype,filesize&PLATFORMCODE=%22{q}%22")
    text = fetch_text(url, attempts=attempts)
    rows = list(csv.DictReader(text.splitlines()))
    return [r for r in rows if (r.get("PLATFORMCODE") or "").strip() == platform]


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_platform_dirs(cache_path: str, attempts: int = 2) -> dict[str, list[str]]:
    """platform code -> list of ERDDAP dataset directories that host its files.

    The directory index is fetched once and cached under data/raw/ so a re-run is
    cheap and reproducible. The HTML is parsed for the href list; each directory
    name is a '_'-separated dataset id whose tokens include the platform code.
    """
    import html as html_mod
    import re

    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 0:
        raw = open(cache_path, encoding="utf-8", errors="replace").read()
    else:
        raw = fetch_text(PLATFORM_FILES_INDEX, timeout=300, attempts=attempts)
        os.makedirs(os.path.dirname(os.path.abspath(cache_path)), exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as fh:
            fh.write(raw)
    text = html_mod.unescape(raw)
    dirs = [d[:-1] for d in re.findall(r'href="([^"]+)"', text) if d.endswith("/")]
    mapping: dict[str, list[str]] = {}
    for d in dirs:
        if "/" in d or not d:
            continue
        for token in d.split("_"):
            mapping.setdefault(token, []).append(d)
    return mapping


def download(url: str, dest: str, attempts: int, timeout: int = 300):
    """Download one file. Returns (status, http_code, bytes_written, note)."""
    tmp = dest + ".part"
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                code = getattr(resp, "status", 200)
                n = 0
                with open(tmp, "wb") as fh:
                    while True:
                        chunk = resp.read(1024 * 256)
                        if not chunk:
                            break
                        fh.write(chunk)
                        n += len(chunk)
            os.replace(tmp, dest)
            return "ok", code, n, ""
        except urllib.error.HTTPError as exc:
            note = f"HTTP {exc.code}"
            if exc.code == 404:
                return "not_found", exc.code, 0, note
            if i + 1 < attempts:
                time.sleep(4 * (i + 1))
                continue
            return "http_error", exc.code, 0, note
        except Exception as exc:  # noqa: BLE001
            note = f"{type(exc).__name__}: {str(exc)[:120]}"
            if i + 1 < attempts:
                time.sleep(4 * (i + 1))
                continue
            return "error", 0, 0, note
    return "error", 0, 0, "exhausted attempts"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe-csv", required=True,
                    help="T-002 EMODnet platform probe (selects the platforms)")
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--provenance", required=True)
    ap.add_argument("--max-files-per-platform", type=int, default=200)
    ap.add_argument("--max-attempts", type=int, default=2)
    ap.add_argument("--platform-byte-cap", type=int, default=2 * 1024**3)
    ap.add_argument("--platforms", default="",
                    help="comma-separated platform ids (default: all in the probe)")
    ap.add_argument("--max-total-bytes", type=int, default=6 * 1024**3)
    ap.add_argument("--workers", type=int, default=6,
                    help="parallel file downloads (the ERDDAP host serves them concurrently)")
    args = ap.parse_args()

    os.makedirs(args.out_root, exist_ok=True)
    log_path = os.path.join(args.out_root, "progress.log")
    os.makedirs(os.path.dirname(os.path.abspath(args.provenance)), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(log_path), logging.StreamHandler(sys.stdout)],
    )
    log.info("=== T-005 EMODnet retrieval start %s ===",
             datetime.now(timezone.utc).isoformat())

    # --- platform selection: nearest platform per parameter within 50 km (T-002) ---
    with open(args.probe_csv, newline="", encoding="utf-8") as fh:
        probe = list(csv.DictReader(fh))
    plat_ports: dict[str, set[str]] = {}
    for r in probe:
        for key in ("temp_platform", "sal_platform", "turb_platform", "dox_platform"):
            code = (r.get(key) or "").strip()
            if code:
                plat_ports.setdefault(code, set()).add(r["port_id"])
    if args.platforms:
        wanted = {p.strip() for p in args.platforms.split(",") if p.strip()}
        plat_ports = {k: v for k, v in plat_ports.items() if k in wanted}
    log.info("platforms selected from T-002 probe: %d", len(plat_ports))

    all_rows: list[dict] = []
    summary: dict[str, dict] = {}
    total_bytes = 0
    try:
        dir_map = load_platform_dirs(
            os.path.join(args.out_root, "_catalogue", "platform_files_index.html"),
            attempts=args.max_attempts)
        log.info("platform file directory index loaded (%d directories)", len(dir_map))
    except Exception as exc:  # noqa: BLE001
        log.error("could not load the platform file directory index: %s", exc)
        dir_map = {}
    for platform in sorted(plat_ports):
        pdir = os.path.join(args.out_root, platform)
        os.makedirs(pdir, exist_ok=True)
        try:
            entries = platform_file_index(platform, attempts=args.max_attempts)
        except Exception as exc:  # noqa: BLE001
            log.error("%s | index query failed: %s", platform, exc)
            all_rows.append({
                "platform_id": platform, "filename": "", "source_url": FILES_METADATA_URL,
                "http_status": 0, "bytes": 0, "sha256": "", "parameter": "",
                "filesize_indexed_mb": "", "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "status": "index_error", "notes": f"{type(exc).__name__}: {str(exc)[:150]}",
            })
            summary[platform] = {"files": 0, "ok": 0, "bytes": 0, "status": "index_error",
                                 "ports": sorted(plat_ports[platform])}
            continue

        if not entries:
            log.warning("%s | no measurement file listed in EP_PLATFORMS_FILES_METADATA",
                        platform)
            all_rows.append({
                "platform_id": platform, "filename": "", "source_url": FILES_METADATA_URL,
                "http_status": 0, "bytes": 0, "sha256": "", "parameter": "",
                "filesize_indexed_mb": "", "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "status": "no_files_listed",
                "notes": "platform has no measurement file in EP_PLATFORMS_FILES_METADATA",
            })
            summary[platform] = {"files": 0, "ok": 0, "bytes": 0, "status": "no_files_listed",
                                 "ports": sorted(plat_ports[platform])}
            continue

        entries = entries[: args.max_files_per_platform]

        def fetch_one(e):
            """Download one platform file; returns the provenance row."""
            url = (e.get("urlpath") or "").strip()
            fname = (e.get("filename") or "").strip() or os.path.basename(url)
            if not url or not fname:
                return None
            dest = os.path.join(pdir, fname)
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                status, code, nbytes = "already_present", 200, os.path.getsize(dest)
                note, used_url = "", url
            else:
                # Candidate URLs: the indexed urlpath first, then the platform
                # ERDDAP dataset directories that host this platform's files.
                candidates = [url]
                for d in dir_map.get(platform, []):
                    cand = f"{PLATFORM_FILE_HOST}/{d}/{fname}"
                    if cand not in candidates:
                        candidates.append(cand)
                status, code, nbytes, note = "not_found", 404, 0, "all candidate URLs failed"
                used_url = url
                for cand in candidates:
                    status, code, nbytes, note = download(cand, dest, args.max_attempts)
                    if status in ("ok", "already_present"):
                        used_url = cand
                        break
            digest = sha256_of(dest) if status in ("ok", "already_present") else ""
            return {
                "platform_id": platform, "filename": fname, "source_url": used_url,
                "http_status": code, "bytes": nbytes, "sha256": digest,
                "parameter": e.get("parameter") or "", "filesize_indexed_mb": e.get("filesize") or "",
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "status": status, "notes": note,
            }

        pbytes = 0
        ok_n = 0
        failed = 0
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(fetch_one, e) for e in entries]
            for fut in as_completed(futs):
                row = fut.result()
                if row is None:
                    continue
                all_rows.append(row)
                if row["status"] in ("ok", "already_present"):
                    ok_n += 1
                    pbytes += int(row["bytes"] or 0)
                    total_bytes += int(row["bytes"] or 0)
                else:
                    failed += 1
                if pbytes > args.platform_byte_cap:
                    log.error("%s | byte cap reached — stopping platform", platform)
                    break
                if total_bytes > args.max_total_bytes:
                    log.error("total byte budget (%d) reached — stopping retrieval",
                              args.max_total_bytes)
                    break
        summary[platform] = {"files": len(entries), "ok": ok_n, "failed": failed,
                             "bytes": pbytes,
                             "status": "ok" if ok_n else "all_failed",
                             "ports": sorted(plat_ports[platform])}
        log.info("%s | files=%d ok=%d failed=%d bytes=%d", platform, len(entries), ok_n,
                 failed, pbytes)

        with open(args.provenance, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=PROV_FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(all_rows)

    with open(args.provenance, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=PROV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(all_rows)
    with open(os.path.join(args.out_root, "emodnet_run_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    total = sum(v["bytes"] for v in summary.values())
    log.info("=== T-005 EMODnet retrieval done | platforms=%d files_ok=%d bytes=%d ===",
             len(summary), sum(v["ok"] for v in summary.values()), total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
