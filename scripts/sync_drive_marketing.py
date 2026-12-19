#!/usr/bin/env python3
"""
ONSFC Zero-Cost Google Drive Marketing Hub Uploader.

Uses the authenticated `gdrive` plugin CLI (`rakeshleela5@gmail.com`) with minimal API
calls (folder-level public reader permission + 1 upload/update per file) so Google's
shared per-minute Drive quota succeeds reliably:
  1. Reuse or create `ONSFC-Marketing-Hub/<YYYY-MM-DD>` on Google Drive.
  2. Share the day folder once (`anyone` / `reader`) so all children inherit public links.
  3. Upload or update 45s (<60s), 68s (>60s) MP4 promo videos, 1080x1080 Ad Cards & .md kits.
  4. Save `data/social/<YYYY-MM-DD>/drive_manifest.json` + `data/social/latest_drive_share.json`.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(r"C:\Users\rakes\.gemini\antigravity\scratch\onsfc-agri-solutions")
SOCIAL_DIR = ROOT / "data" / "social"
ROOT_FOLDER_NAME = "ONSFC-Marketing-Hub"
PARENS_ID_RE = re.compile(r"\(ID:\s*([A-Za-z0-9_-]{10,80})\)")


def resolve_gdrive_bin() -> str:
    found = shutil.which("gdrive")
    if found:
        return found
    raise FileNotFoundError("gdrive plugin CLI not found on PATH")


def _extract_id_from_text(raw: str) -> str:
    m = PARENS_ID_RE.search(raw or "")
    if m:
        return m.group(1).strip()
    m2 = re.search(r"(?:Id|id)\s*:\s*([A-Za-z0-9_-]{10,80})", raw or "")
    if m2:
        return m2.group(1).strip()
    return ""


def run_gdrive(args: List[str], expect_json: bool = True, retries: int = 6) -> Any:
    cmd = [resolve_gdrive_bin()] + args
    if expect_json and "--json" not in cmd:
        cmd.append("--json")

    backoffs = [6, 15, 30, 45, 65, 75]
    last_err = ""
    for attempt in range(retries):
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        combined = f"{out}\n{err}"
        if proc.returncode == 0:
            time.sleep(1.5)
            if not expect_json:
                return out
            if not out:
                return {}
            try:
                return json.loads(out)
            except json.JSONDecodeError:
                fid = _extract_id_from_text(out)
                return {"id": fid, "raw": out} if fid else {"raw": out}

        last_err = combined
        is_rate_limit = any(k in combined for k in ("RATE_LIMIT_EXCEEDED", "rateLimitExceeded", "Quota exceeded", "403", "429"))
        if is_rate_limit and attempt < retries - 1:
            time.sleep(backoffs[min(attempt, len(backoffs) - 1)])
            continue
        break

    raise RuntimeError(f"gdrive {' '.join(args[:3])} failed: {last_err[-600:]}")


def find_or_create_folder(name: str, parent_id: Optional[str] = None) -> Dict[str, Any]:
    if parent_id:
        children = run_gdrive(["readonly", "ls", parent_id, "--max", "200"]) or []
    else:
        children = run_gdrive(["readonly", "search", "--name-contains", name]) or []
    if isinstance(children, list):
        for item in children:
            if item.get("name") == name and item.get("mimeType") == "application/vnd.google-apps.folder":
                return item
    cmd = ["mutate", "mkdir", name]
    if parent_id:
        cmd.extend(["--parent", parent_id])
    created = run_gdrive(cmd)
    if isinstance(created, dict) and created.get("id"):
        return created
    found = run_gdrive(["readonly", "search", "--name-contains", name]) or []
    if isinstance(found, list):
        for item in found:
            if item.get("name") == name:
                return item
    raise RuntimeError(f"Created folder {name} but could not resolve Drive ID: {created}")


def ensure_public_reader(file_id: str) -> None:
    try:
        run_gdrive(
            ["mutate", "share", file_id, "--type", "anyone", "--role", "reader", "--notify=false"],
            expect_json=False,
            retries=4,
        )
    except Exception:
        pass


def upsert_file(local_path: Path, parent_id: str, existing_map: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    name = local_path.name
    existing = existing_map.get(name)
    if existing and existing.get("id"):
        fid = existing["id"]
        run_gdrive(["mutate", "update", fid, str(local_path)])
    else:
        res = run_gdrive(["mutate", "upload", str(local_path), "--parent", parent_id])
        fid = res.get("id", "") if isinstance(res, dict) else ""
        if not fid:
            children = run_gdrive(["readonly", "ls", parent_id, "--max", "200"]) or []
            for ch in children if isinstance(children, list) else []:
                if ch.get("name") == name:
                    fid = ch.get("id", "")
                    break
    if not fid:
        raise RuntimeError(f"Upload failed to return Drive ID for {local_path}")
    return {
        "id": fid,
        "name": name,
        "size_bytes": local_path.stat().st_size,
        "webViewLink": f"https://drive.google.com/file/d/{fid}/view?usp=sharing",
    }


def collect_day_assets(day_dir: Path) -> List[Path]:
    files: List[Path] = []
    vid_dir = day_dir / "videos"
    if vid_dir.exists():
        files.extend(sorted(vid_dir.glob("*_short_45s.mp4")))
        files.extend(sorted(vid_dir.glob("*_long_68s.mp4")))
        files.extend(sorted(vid_dir.glob("*_45s.srt")))
        files.extend(sorted(vid_dir.glob("*_68s.srt")))
        files.extend(sorted(vid_dir.glob("*_1080x1080_ad.png")))
    for md_name in ("div1_staples.md", "div2_exim.md", "div3_byproducts.md"):
        p = day_dir / md_name
        if p.exists():
            files.append(p)
    files.extend(sorted(day_dir.glob("youtube_*.md")))
    return files


def sync_day_to_drive(date_str: str, folder_id_override: str = "", root_id_override: str = "") -> Dict[str, Any]:
    day_dir = SOCIAL_DIR / date_str
    assets = collect_day_assets(day_dir)
    if not assets:
        raise FileNotFoundError(f"No marketing assets found under {day_dir}")

    if root_id_override:
        root_id = root_id_override
    else:
        root_folder = find_or_create_folder(ROOT_FOLDER_NAME)
        root_id = root_folder["id"]

    if folder_id_override:
        day_id = folder_id_override
    else:
        day_folder = find_or_create_folder(date_str, parent_id=root_id)
        day_id = day_folder["id"]

    ensure_public_reader(day_id)
    folder_url = f"https://drive.google.com/drive/folders/{day_id}?usp=sharing"

    existing_children = run_gdrive(["readonly", "ls", day_id, "--max", "200"]) or []
    existing_map = {item["name"]: item for item in existing_children if isinstance(item, dict) and item.get("name")}

    uploaded: Dict[str, Dict[str, Any]] = {}
    manifest_path = day_dir / "drive_manifest.json"
    for idx, asset in enumerate(assets, start=1):
        print(f"[{idx}/{len(assets)}] Uploading {asset.name}...", flush=True)
        uploaded[asset.name] = upsert_file(asset, day_id, existing_map)
        print(f"[{idx}/{len(assets)}] OK {uploaded[asset.name]['webViewLink']}", flush=True)
        partial = {
            "date_ist": date_str,
            "root_folder_id": root_id,
            "folder_id": day_id,
            "folder_url": folder_url,
            "files": uploaded,
        }
        manifest_path.write_text(json.dumps(partial, indent=2, ensure_ascii=False), encoding="utf-8")

    manifest = {
        "date_ist": date_str,
        "root_folder_id": root_id,
        "folder_id": day_id,
        "folder_url": folder_url,
        "files": uploaded,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    (SOCIAL_DIR / "latest_drive_share.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload ONSFC daily promo videos & copy kits to Google Drive")
    parser.add_argument("--date", default="", help="IST date YYYY-MM-DD (defaults to today IST)")
    parser.add_argument("--folder-id", default="", help="Reuse known Drive subfolder ID to save API calls")
    parser.add_argument("--root-id", default="", help="Reuse known Drive root folder ID")
    args = parser.parse_args()

    ist_tz = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    date_str = args.date or datetime.datetime.now(ist_tz).date().isoformat()
    manifest = sync_day_to_drive(date_str, folder_id_override=args.folder_id, root_id_override=args.root_id)
    print(json.dumps({
        "date_ist": date_str,
        "folder_url": manifest["folder_url"],
        "uploaded_count": len(manifest["files"]),
        "files": {k: v["webViewLink"] for k, v in manifest["files"].items()},
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
