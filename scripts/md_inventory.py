#!/usr/bin/env python3
# 使い方:
#   python3 md_inventory.py                 既定の対象（ホーム直下の常設ファイル）の棚卸しを JSON で標準出力へ出す
#   python3 md_inventory.py FILE...         対象ファイルを指定する
#   python3 md_inventory.py --state PATH    前回結果を PATH に保存し、次回実行時にバイト数の増減を比較する
# 週次監査（units/unit-14.md）の入力用。対象ファイルは読み取り専用（--state 指定時の状態ファイルへの書き込みを除く）。
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone

DEFAULT_TARGETS = [
    "AGENTS.md",
    "SOUL.md",
    "IDENTITY.md",
    "USER.md",
    "MEMORY.md",
    "TOOLS.md",
    "PROACTIVE_PREFERENCES.md",
]

BULLET_RE = re.compile(r"^\s*(?:[-*+]|・)\s")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
DUP_MIN_LEN = 30
DUP_PREFIX_LEN = 80


def inventory_file(path):
    """1ファイル分の棚卸し。存在しない場合は exists=False で返す。"""
    entry = {"path": path, "exists": False}
    if not os.path.isfile(path):
        return entry, []
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()
    dates = DATE_RE.findall(text)
    entry.update({
        "exists": True,
        "bytes": len(raw),
        "lines": len(lines),
        "bullets": sum(1 for ln in lines if BULLET_RE.match(ln)),
        "dated_lines": sum(1 for ln in lines if DATE_RE.search(ln)),
        "oldest_date": min(dates) if dates else None,
        "newest_date": max(dates) if dates else None,
    })
    return entry, lines


def main():
    parser = argparse.ArgumentParser(description="Markdown 棚卸し（サイズ・行数・項目数・重複行・日付つき記述）")
    parser.add_argument("files", nargs="*", help="対象ファイル（省略時はホーム直下の常設ファイル）")
    parser.add_argument("--state", default=None, help="前回結果の保存先（指定時のみ比較と保存を行う）")
    args = parser.parse_args()

    home = os.path.expanduser("~")
    targets = args.files if args.files else [os.path.join(home, n) for n in DEFAULT_TARGETS]
    labels = [os.path.basename(p) for p in targets]

    files_out = []
    dated_out = {}
    line_to_files = {}
    current_bytes = {}

    for label, path in zip(labels, targets):
        entry, lines = inventory_file(path)
        files_out.append(entry)
        if not entry["exists"]:
            continue
        current_bytes[label] = entry["bytes"]
        dated_out[label] = {
            "count": entry["dated_lines"],
            "oldest_date": entry["oldest_date"],
            "newest_date": entry["newest_date"],
        }
        for ln in lines:
            norm = ln.strip()
            if len(norm) >= DUP_MIN_LEN:
                line_to_files.setdefault(norm, set()).add(label)

    duplicates = [
        {"line_prefix": ln[:DUP_PREFIX_LEN], "files": sorted(fs)}
        for ln, fs in sorted(line_to_files.items())
        if len(fs) >= 2
    ]

    comparison = {"available": False, "deltas": {}}
    previous = None
    if args.state and os.path.isfile(args.state):
        try:
            with open(args.state, encoding="utf-8") as f:
                previous = json.load(f).get("files", {})
        except (json.JSONDecodeError, OSError):
            previous = None
    if previous is not None:
        comparison["available"] = True
        for label in labels:
            prev = previous.get(label)
            cur = current_bytes.get(label)
            comparison["deltas"][label] = {
                "previous_bytes": prev,
                "current_bytes": cur,
                "delta_bytes": (cur - prev) if (prev is not None and cur is not None) else None,
            }

    now = datetime.now(timezone.utc).isoformat()
    print(json.dumps({
        "generated_at": now,
        "files": files_out,
        "duplicate_lines": duplicates,
        "dated_lines": dated_out,
        "comparison": comparison,
    }, ensure_ascii=False, indent=2))

    if args.state:
        with open(args.state, "w", encoding="utf-8") as f:
            json.dump({"generated_at": now, "files": current_bytes}, f,
                      ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
