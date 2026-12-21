#!/usr/bin/env python3
"""md_write_check.py — 書き込み時点の劣化検出（markdown_maintenance スキル付属）

生きた文書への大きな追記・新規作成の前に書き手が実行する検査スクリプト。
常駐物ではなくオンデマンド実行のみ。

検査項目:
  - サイズ（バイト／行数）
  - 同一ファイル内の重複ブロック（空行区切りの段落を正規化し、40字以上で重複するもの）
  - 複数ファイル間の重複行（30字以上の同一行が別ファイルにも現れるもの）
  - 太字マーカー（**）の出現数

使い方:
  md_write_check.py FILE [FILE ...]        # ファイル単位の検査＋ファイル間重複
終了コード: 重複（ブロック／行）が1件でもあれば 1、無ければ 0。
"""
import re
import sys
from collections import defaultdict

MIN_BLOCK_CHARS = 40
MIN_LINE_CHARS = 30


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def check_file(path: str) -> dict:
    raw = open(path, encoding="utf-8").read()
    lines = raw.splitlines()
    blocks = [normalize(b) for b in re.split(r"\n\s*\n", raw)]
    seen = {}
    dup_blocks = []
    for b in blocks:
        if len(b) < MIN_BLOCK_CHARS:
            continue
        if b in seen:
            dup_blocks.append(b[:80])
        else:
            seen[b] = True
    return {
        "path": path,
        "bytes": len(raw.encode("utf-8")),
        "lines": len(lines),
        "bold": raw.count("**"),
        "dup_blocks": dup_blocks,
        "long_lines": {normalize(l) for l in lines if len(normalize(l)) >= MIN_LINE_CHARS},
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    results = [check_file(p) for p in argv[1:]]
    problems = 0
    for r in results:
        print(f"== {r['path']}: {r['bytes']} B / {r['lines']} lines / bold ** x{r['bold']}")
        for d in r["dup_blocks"]:
            problems += 1
            print(f"   DUP-BLOCK: {d}...")
    if len(results) > 1:
        owners = defaultdict(list)
        for r in results:
            for l in r["long_lines"]:
                owners[l].append(r["path"])
        for line, paths in owners.items():
            if len(paths) > 1:
                problems += 1
                print(f"   DUP-LINE across {paths}: {line[:80]}...")
    print(f"result: {'NG' if problems else 'OK'} ({problems} duplicate findings)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
