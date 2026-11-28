#!/usr/bin/env python3
"""Bangun playlist.m3u (format M3U8) untuk TiviMate / OTT Navigator.

Sumber data: data/channels.json

Pemakaian:
    python3 scripts/build_playlist.py            # bangun playlist dari data
    python3 scripts/build_playlist.py --check    # tes semua stream dulu, yang mati dibuang
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "channels.json"
PLAYLIST_FILE = ROOT / "playlist.m3u"
STATUS_FILE = ROOT / "status.json"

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


def is_alive(url: str, timeout: int = 12) -> tuple[bool, str]:
    """Cek apakah URL masih mengembalikan playlist HLS."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-2047"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read(2048).decode("utf-8", "ignore")
            content_type = (response.headers.get("Content-Type") or "").lower()
    except Exception as error:  # noqa: BLE001 - error jaringan apa pun berarti stream mati
        return False, str(error)
    if "#EXTM3U" in body or "mpegurl" in content_type:
        return True, ""
    return False, f"bukan playlist HLS ({content_type or 'tanpa content-type'})"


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
            lines.append(channel["url"])
            count += 1
    return "\n".join(lines) + "\n", count


def main() -> int:
    config = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    check = "--check" in sys.argv

    status = None
    if check:
        status = {}
        for channel in config.get("channels", []):
            alive, reason = is_alive(channel["url"])
            status[channel["url"]] = {
                "name": channel.get("name", ""),
                "alive": alive,
                "reason": reason,
            }
            print(("OK    " if alive else "MATI  ") + channel.get("name", ""))
        STATUS_FILE.write_text(
            json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    if status is not None:
        alive = sum(1 for item in status.values() if item["alive"])
        if alive * 2 < len(status):
            # Jaringan yang dipakai mengecek kemungkinan diblokir: jangan sampai
            # playlist jadi kosong karena hasil tes yang tidak bisa dipercaya.
            print("PERINGATAN: mayoritas stream gagal dites, playlist tidak difilter.")
            status = None

    text, count = render(config, status)
    PLAYLIST_FILE.write_text(text, encoding="utf-8")

    total = len(config.get("channels", []))
    print(f"\n{PLAYLIST_FILE.name}: {count} channel ditulis dari {total} di data.")

    if status is not None:
        dead = [item["name"] for item in status.values() if not item["alive"]]
        if dead:
            print("stream mati (tidak ikut ditulis): " + ", ".join(dead))
    return 0


if __name__ == "__main__":
    sys.exit(main())
