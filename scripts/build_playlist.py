#!/usr/bin/env python3
"""Bangun playlist.m3u (format M3U8) untuk TiviMate / OTT Navigator.

Sumber data: data/channels.json

Pemakaian:
    python3 scripts/build_playlist.py                   # bangun playlist dari data
    python3 scripts/build_playlist.py --check           # tes semua stream, yang mati tidak ditulis
    python3 scripts/build_playlist.py --check --prune   # sekalian hapus yang mati dari data
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "channels.json"
DEAD_FILE = ROOT / "data" / "dead.json"
PLAYLIST_FILE = ROOT / "playlist.m3u"
STATUS_FILE = ROOT / "status.json"

TIMEOUT = 12      # detik per percobaan
ATTEMPTS = 2      # stream dianggap mati setelah gagal dua kali
WORKERS = 8       # jumlah stream yang dites bersamaan

# Urutan atribut EXTINF. Atribut yang nilainya kosong tidak ditulis.
ATTRS = ("tvg-id", "tvg-name", "tvg-logo", "tvg-country", "tvg-language", "group-title")


def extinf(channel: dict) -> str:
    values = {
        "tvg-id": channel.get("id", ""),
        "tvg-name": channel.get("name", ""),
        "tvg-logo": channel.get("logo", ""),
        "tvg-country": channel.get("country", ""),
        "tvg-language": channel.get("language", ""),
        "group-title": channel.get("group", ""),
    }
    parts = [f'{key}="{values[key]}"' for key in ATTRS if values[key]]
    name = channel.get("name", "")
    return "#EXTINF:-1 " + " ".join(parts) + "," + name


def extra_lines(channel: dict) -> list[str]:
    """Baris header kustom untuk VLC (#EXTVLCOPT) dan Kodi (#KODIPROP).

    TiviMate/OTT Player mengabaikan baris ini, jadi channel yang butuh header
    hanya jalan di VLC/Kodi — sisanya di playlist tetap normal.
    """
    headers = channel.get("headers") or {}
    referrer = headers.get("referrer", "")
    user_agent = headers.get("user-agent", "")
    lines = []
    if referrer:
        lines.append(f"#EXTVLCOPT:http-referrer={referrer}")
    if user_agent:
        lines.append(f"#EXTVLCOPT:http-user-agent={user_agent}")
    stream_headers = "|".join(
        f"{name}={value}"
        for name, value in (("Referer", referrer), ("User-Agent", user_agent))
        if value
    )
    if stream_headers:
        lines.append(f"#KODIPROP:inputstream.adaptive.stream_headers={stream_headers}")
    return lines


def probe(url: str, headers: dict | None = None) -> tuple[bool, str]:
    """Satu percobaan: apakah URL masih mengembalikan playlist HLS."""
    request_headers = {"User-Agent": "Mozilla/5.0", "Range": "bytes=0-2047"}
    extra = headers or {}
    if extra.get("referrer"):
        request_headers["Referer"] = extra["referrer"]
    if extra.get("user-agent"):
        request_headers["User-Agent"] = extra["user-agent"]
    request = urllib.request.Request(url, headers=request_headers)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            body = response.read(2048).decode("utf-8", "ignore")
            content_type = (response.headers.get("Content-Type") or "").lower()
    except Exception as error:  # noqa: BLE001 - error jaringan apa pun berarti stream mati
        return False, str(error)
    if "#EXTM3U" in body or "mpegurl" in content_type:
        return True, ""
    return False, f"bukan playlist HLS ({content_type or 'tanpa content-type'})"


def is_alive(url: str, headers: dict | None = None) -> tuple[bool, str]:
    """Dua percobaan, supaya stream yang cuma "ngadat" sesaat tidak ikut dibuang."""
    reason = ""
    for attempt in range(ATTEMPTS):
        alive, reason = probe(url, headers)
        if alive:
            return True, ""
        if attempt + 1 < ATTEMPTS:
            time.sleep(1)
    return False, reason


def check_all(channels: list[dict]) -> dict[str, dict]:
    status: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {
            pool.submit(is_alive, channel["url"], channel.get("headers")): channel
            for channel in channels
        }
        for future in as_completed(futures):
            channel = futures[future]
            alive, reason = future.result()
            status[channel["url"]] = {
                "name": channel.get("name", ""),
                "group": channel.get("group", ""),
                "alive": alive,
                "reason": reason,
            }
            print(("OK    " if alive else "MATI  ") + channel.get("name", ""), flush=True)
    return status


def render(config: dict, status: dict | None) -> tuple[str, int]:
    epg = (config.get("epg") or [""])[0]
    header = "#EXTM3U"
    if epg:
        header = f'#EXTM3U url-tvg="{epg}" x-tvg-url="{epg}"'

    lines = [header]
    count = 0
    for group in config.get("groups", []):
        for channel in config.get("channels", []):
            if channel.get("group") != group:
                continue
            if status is not None and not status.get(channel["url"], {}).get("alive", False):
                continue
            lines.append(extinf(channel))
            lines.extend(extra_lines(channel))
            lines.append(channel["url"])
            count += 1
    return "\n".join(lines) + "\n", count


def write_status(status: dict[str, dict], **extra) -> None:
    alive_count = sum(1 for item in status.values() if item["alive"])
    payload = {
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "total": len(status),
        "alive": alive_count,
        "dead": len(status) - alive_count,
        "channels": status,
        **extra,
    }
    STATUS_FILE.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def prune(config: dict, status: dict[str, dict]) -> int:
    """Hapus channel yang mati dari data, catatannya disimpan di data/dead.json."""
    dead_urls = {url for url, item in status.items() if not item["alive"]}
    removed = [channel for channel in config.get("channels", []) if channel["url"] in dead_urls]
    if not removed:
        return 0

    config["channels"] = [
        channel for channel in config.get("channels", []) if channel["url"] not in dead_urls
    ]
    DATA_FILE.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    record: dict[str, dict] = {}
    if DEAD_FILE.exists():
        record = json.loads(DEAD_FILE.read_text(encoding="utf-8"))
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for channel in removed:
        record[channel["url"]] = dict(channel, removed=today)
    DEAD_FILE.write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return len(removed)


def main() -> int:
    config = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    channels = config.get("channels", [])
    check = "--check" in sys.argv
    prune_dead = "--prune" in sys.argv

    status = None
    if check:
        print(f"Mulai tes {len(channels)} stream...")
        status = check_all(channels)
        alive_count = sum(1 for item in status.values() if item["alive"])
        if channels and alive_count * 2 < len(channels):
            # Jaringan yang dipakai mengecek kemungkinan diblokir: jangan sampai
            # playlist jadi kosong dan channel bagus ikut terhapus.
            print("PERINGATAN: mayoritas stream gagal dites, playlist dan data tidak diubah.")
            write_status(status, aborted=True, pruned=0)
            return 1

    text, count = render(config, status)
    PLAYLIST_FILE.write_text(text, encoding="utf-8")

    pruned = prune(config, status) if (check and prune_dead and status is not None) else 0
    if check and status is not None:
        write_status(status, aborted=False, pruned=pruned)

    total = len(config.get("channels", []))
    print(f"\n{PLAYLIST_FILE.name}: {count} channel ditulis dari {total} di data.")
    if pruned:
        print(f"{pruned} channel mati dihapus dari data (catatan di {DEAD_FILE.name}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
