#!/usr/bin/env python3
"""md_write_check.py — 書き込み時点の劣化検出（markdown_maintenance スキル付属）

生きた文書への大きな追記・新規作成の前に書き手が実行する検査スクリプト。
常駐物ではなくオンデマンド実行のみ。

検査項目:
  - サイズ（バイト／行数）
  - 同一ファイル内の重複ブロック（空行区切りの段落を正規化し、40字以上で重複するもの）
  - 複数ファイル間の重複行（30字以上の同一行が別ファイルにも現れるもの）
  - 太字マーカー（**）の出現数
  - 参照先の実在（2026-12-25 追加。設計 review-system-adjustment-design-20261225
    第5.1節・実施単位4）: 対象文書中の次の参照を抽出し、実在を検査する
      (a) 絶対パス（~/ で始まるもの）
      (b) muse.read の path= 参照（相対指定はホームディレクトリ基点で解決する）
      (c) 見出し文字列を名指す参照（「＜見出し＞」節の形、およびファイル参照の
          直後に置かれた「＜見出し＞」。対象ファイル内の見出し文字列と照合する）
      (d) Markdown リンク形式の相対パス参照とアンカーの実在は、段2
          （markdown-maintenance-redesign-design-20261225）で部品へ移した:
          check_runner.py 経由の lychee が担い、結果は BROKEN-REF [lychee]
          として合否へ数える。固有検査では (d) の実在判定は行わない
          （見出し照合の対象ファイル決定にはリンク先の抽出だけを使う）。
    プレースホルダを含むパス（<...>・*・?・YYYY-MM-DD 等）は判定対象にしない。
    「〜は存在せず／存在しない」と明記されたパスは不存在の記録として扱い、
    判定対象にしない。見出しの照合は、明示的なファイル参照がある行と
    「本ファイル」等の手がかりがある行に限り、見出し末尾の括弧書きを
    落とした形でも照合する（対象ファイルと対象文書自身の見出しの和集合）。
  - 固定値・相対時間表現の候補提示（2026-12-25 追加。設計
    doc-freshness-design-20261225 機構1・実施単位3）: 次を候補として出す
      (a) 件数・本数・版数等の変動値を固定値で書いた箇所
          （数字＋件／本／個／ファイル／ツール／スキル／コネクタ／版）
      (b) 参照点のない相対時間表現（現在／最新／近日／最近／近々／目下／今後）
    検出は候補提示までとし、終了コードには影響しない。置換（参照形化）の
    判定は書き手が行う。既存の死行・日付つき行の検出と同じ層の追加であり、
    入口の呼び出し形は変えない。
  - MEMORY.md の詳細混入の候補提示（2026-12-25 追加。設計
    memory-heartbeat-reduction-design-20261225）: MEMORY.md の項目のうち
    文の数（「。」の数）が4つ以上のものを memory-form 候補として出す。
    候補提示までとし、終了コードには影響しない（合否の閾値ではない）。
  - 既定の言い直し（2026-12-25 追加。設計
    default-restatement-gate-design-20261225 第7.3節）: restate_check.py で
    Muse 公式ドキュメント（~/docs/）に文章化された既定への言い直し候補を出す。
    確度高は RESTATE として数え終了コードへ影響させ、候補は RESTATE-CANDIDATE
    として報告のみとする。常時有効とし、無効化フラグは付けない。
  - ポインタ構造（2026-12-25 追加。設計
    pointer-structure-gate-design-20261225）: structure_check.py で構造の
    検出（skill-size／standing-size／standing-detail／naming／ref-depth）を
    出す。確度「高」（SKILL.md 500行以上）は STRUCTURE として数え終了
    コードへ影響させ、候補は STRUCTURE-CANDIDATE として報告のみとする。
    常時有効とし、無効化フラグは付けない。
  - 常設項目数（AGENTS.md＋MEMORY.md が引数に含まれる場合）: 「- 」で始まる行を
    1項目として機械集計し、合計と常設100件（方向基準。2026-12-24 ユーザー判断で
    関門ではなく評価軸は0への近さ）との差を報告する。超過は報告のみで、
    終了コードには影響しない（A6 維持の門番。数え方は2層のうち①常設）

  - メモリ仕分けの関門部品（2026-12-26 追加。設計
    memory-allocation-revision-design-20261226 第4節）: MEMORY.md 編集の
    書き込み関門（memory_allocation_gate: 追加・変更される項目への種別
    タグ T0〜T6 の必須化と、T0／T1／T5 の項目の拒否。md_edit.py が
    ~/MEMORY.md の編集で使う）と、混入候補の表層抽出
    （memory_allocation_suspects: followup_scan.py の
    memory_allocation_suspect 信号が使う。パターンは allocation.md
    付録A が正本）。本スクリプト単独の検査項目には含めない。
  - 場面ポインタの表層抽出（2026-12-27 追加。設計
    pointer-allocation-design-20261227 要素2・要素3）:
    scene_pointer_suspects が、同じ memory_allocation_suspect 信号の
    理由コード scene_pointer 用の候補抽出を担う（Detail Files 節の
    メモリ系でない指す先と、Facts／Preferences の強い形のみ。
    書き込み時点の阻止には使わない）。
  - コマンド正規形（2026-12-25 追加。設計 command-form-mechanism-design
    -20261225 の実施単位3）: command_form.py で文書内のコマンドの形の検出を
    出す。COMMAND-FORM-CANDIDATE として報告のみとし、終了コードには影響
    しない（本ツールは読み取り専用であり、正規化の適用は DIC 第1層の是正
    適用が担う）。候補には対象ファイルへの正規化コマンド（生コマンド）を
    併記する。check_file の返り値には command_form キー（検出のリスト）を
    追加し、既存のキーと型は変えない。
  - 部品検査（2026-12-25 追加。設計 markdown-maintenance-redesign-design
    -20261225 段2）: check_runner.py をサブプロセスで実行し、版固定ツール
    （rumdl=構造 lint、lychee=相対リンク・ローカルファイル・アンカーの
    実在、textlint=日本語文章面）の結果を受ける。lychee の検出は参照切れ
    として合否へ数え、rumdl／textlint の検出は TOOL-FINDING として候補層
    で表示する（終了コードに影響しない）。check_runner.py が未実施
    （終了コード2）で終わった場合は、本スクリプトも CHECK-RUNNER-FAILED
    を表示して終了コード 2 で終わる。

使い方:
  md_write_check.py [--skip-ref-check] [--skip-tool-check] FILE [FILE ...]
        # ファイル単位の検査＋ファイル間重複
        # --skip-ref-check: 参照実在の検査を行わない（従来の重複検査のみ。
        #   部品側では lychee の結果を合否へ数えない）
        # --skip-tool-check: 部品検査（check_runner.py）を実行しない
終了コード: 重複（ブロック／行）・参照切れ・既定の言い直し（確度高）・ポインタ構造（確度高）が1件でもあれば 1、無ければ 0。
             2 は使い方エラー、または部品検査の未実施。
"""
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import restate_check  # noqa: E402
import structure_check  # noqa: E402
import command_form  # noqa: E402

MIN_BLOCK_CHARS = 40
MIN_LINE_CHARS = 30

HOME = os.path.expanduser("~")

# パスの終端として扱う文字（日本語の句読点・括弧・区切りをパスに含めない）
_PATH_STOP = r"\s<>\"'`）)】」』「『（、。，；：／・|"
ABS_PATH_RE = re.compile(r"~/[^\s<>\"'`）)】」』「『（、。，；：／・|]+")
MUSE_READ_RE = re.compile(r"muse\.read\s+path=([^\s<>\"'`）)】」』「『（、。，；：／・|]+)")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
# 見出し名指し: 「X」節／「X」の節／「X」見出し、および『X』節
HEADING_NAMED_RE = re.compile(r"[「『]([^」』]{1,80})[」』]\s*(?:の)?\s*(?:節|見出し)")
BARE_MD_RE = re.compile(r"(?<![\w/.-])([\w.-]+\.md)")
REL_MD_RE = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)+[\w.-]+\.md)")
ANY_MD_RE = re.compile(r"[\w./-]+\.md\b")
TRAILING_PUNCT = ".,;:、。，"
# 機構1の候補提示（固定値・相対時間表現）。候補であり合否判定ではない
FIXED_VALUE_RE = re.compile(r"\d[\d,]*\s*(?:件|本|個|ファイル|ツール|スキル|コネクタ|版)")
RELATIVE_TIME_RE = re.compile(r"(?:現在|最新|近日|最近|近々|目下|今後)")


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _is_placeholder(path: str) -> bool:
    return any(c in path for c in "<>*?[]") or "..." in path or "…" in path or "$" in path \
        or re.search(r"(YYYY|XXXX|NNNN)", path) is not None


def _clean_ref(raw: str) -> str:
    """断片（#以降＝アンカーのスラッグ）を落とし、末尾の句読点を除く。"""
    ref = raw.split("#", 1)[0]
    return ref.rstrip(TRAILING_PUNCT)


def _resolve(ref: str, base_dir: str, muse_read: bool = False) -> str:
    ref = unquote(ref)
    if ref.startswith("~/"):
        return os.path.join(HOME, ref[2:])
    if ref.startswith("/"):
        return ref
    if muse_read:
        # muse.read の相対指定はホームディレクトリ基点で解決される
        return os.path.join(HOME, ref)
    return os.path.normpath(os.path.join(base_dir, ref))


def _headings_of(path: str, cache: dict) -> set:
    if path in cache:
        return cache[path]
    headings = set()
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = HEADING_RE.match(line.rstrip("\n"))
                if m:
                    h = m.group(1)
                    h = h.replace("**", "").replace("`", "").strip()
                    if h:
                        headings.add(h)
                        # 見出し末尾の括弧書き（例:「根拠…（正本）」）を落とした形も
                        # 名指しの照合対象にする（参照側は括弧書きなしで名指すため）
                        stripped = re.sub(r"[（(][^（）()]*[）)]\s*$", "", h).strip()
                        if stripped:
                            headings.add(stripped)
    except OSError:
        pass
    cache[path] = headings
    return headings


def check_references(path: str, raw: str) -> list:
    """参照先の実在の検査。壊れた参照のリスト（dict: line/kind/ref/detail）を返す。"""
    findings = []
    base_dir = os.path.dirname(os.path.abspath(path))
    heading_cache = {}
    seen = set()

    def add(line_no, kind, ref, detail):
        key = (line_no, kind, ref)
        if key not in seen:
            seen.add(key)
            findings.append({"line": line_no, "kind": kind, "ref": ref, "detail": detail})

    for line_no, line in enumerate(raw.splitlines(), 1):
        # 「〜は存在せず／存在しない」と明記されたパスは、不存在の記録であって
        # 壊れた参照ではないため、ファイル実在の判定対象から外す
        states_missing = ("存在せず" in line) or ("存在しない" in line)
        occupied = []  # (start, end) muse.read 値とリンク先の範囲（絶対パスの二重数え防止）

        # (b) muse.read の path= 参照
        muse_targets = []
        for m in MUSE_READ_RE.finditer(line):
            occupied.append(m.span(1))
            ref = _clean_ref(m.group(1))
            if not ref or _is_placeholder(ref):
                continue
            resolved = _resolve(ref, base_dir, muse_read=True)
            muse_targets.append((m.end(1), resolved))
            if not states_missing and not os.path.exists(resolved):
                add(line_no, "muse-read", ref, f"実在しない: {resolved}")

        # (d) Markdown リンク形式の相対パス参照の実在は部品（lychee）が
        # 担う（段2）。ここでは見出し照合の対象ファイル決定のため、リンク先の
        # 抽出だけを行う
        link_targets = []
        for m in MD_LINK_RE.finditer(line):
            occupied.append(m.span(1))
            raw_ref = m.group(1)
            if SCHEME_RE.match(raw_ref) or raw_ref.startswith("//"):
                continue
            ref = _clean_ref(raw_ref)
            if not ref or _is_placeholder(ref):
                continue  # 純アンカーリンク（#...）は ref が空になり対象外
            resolved = _resolve(ref, base_dir)
            link_targets.append((m.end(1), resolved))

        # (a) 絶対パス（~/ で始まるもの。(b)(d) と重なる範囲は除く）
        abs_targets = []
        for m in ABS_PATH_RE.finditer(line):
            if any(s <= m.start() < e for s, e in occupied):
                continue
            ref = _clean_ref(m.group(0))
            if not ref or _is_placeholder(ref):
                continue
            resolved = _resolve(ref, base_dir)
            abs_targets.append((m.end(0), resolved))
            if not states_missing and not os.path.exists(resolved):
                add(line_no, "abs-path", ref, f"実在しない: {resolved}")

        # (c) 見出し文字列を名指す参照
        # 対象ファイルの決定: 明示的な参照（(a)(b)(d)）で実在する .md を最優先する。
        # 明示的な参照が無い行は、「本ファイル」等の同文書への手がかりがある場合
        # だけ、素のファイル名トークンの解決先または対象文書自身を対象にする。
        # それ以外の行の「＜見出し＞」節は、他文書へ持たせる節名の引用等と
        # 機械的に区別できないため判定しない（誤検知を生まない範囲に留める）。
        md_targets = []
        for _e, resolved in muse_targets + link_targets + abs_targets:
            if resolved.endswith(".md") and os.path.isfile(resolved):
                md_targets.append(resolved)
        if not md_targets and any(cue in line for cue in
                                  ("本ファイル", "同ファイル", "本書", "このファイル")):
            for bm in list(BARE_MD_RE.finditer(line)) + list(REL_MD_RE.finditer(line)):
                cand = _resolve(bm.group(1), base_dir)
                if os.path.isfile(cand):
                    md_targets.append(cand)
            if not md_targets and not ANY_MD_RE.search(line):
                md_targets = [os.path.abspath(path)]

        candidates = []  # (見出し文字列, match)
        for m in HEADING_NAMED_RE.finditer(line):
            candidates.append((m.group(1).strip(), m))
        # ファイル参照の直後に置かれた「見出し」（節の語が無い形）
        for end_pos, _resolved in muse_targets + link_targets + abs_targets:
            rest = line[end_pos:end_pos + 90]
            qm = re.match(r"[^\w]{0,3}[「『]([^」』]{1,80})[」』]", rest)
            if qm:
                candidates.append((qm.group(1).strip(), end_pos))

        if md_targets:
            union = set()
            # 同じ行には対象文書自身の見出しへの参照も混在し得るため、
            # 対象文書自身の見出しも照合の和集合に含める
            for t in md_targets + [os.path.abspath(path)]:
                union |= _headings_of(t, heading_cache)
            for cand, _m in candidates:
                if not cand or cand.startswith("第") or _is_placeholder(cand):
                    continue
                norm = cand.replace("**", "").replace("`", "").strip()
                if norm not in union:
                    add(line_no, "heading", cand,
                        f"見出しが無い: {', '.join(md_targets)}")

    return findings


def check_candidates(raw: str, path: str = "") -> list:
    """固定値・相対時間表現の候補提示。dict: line/kind/match/text を返す。

    候補提示までとし、置換の判定は書き手が行う（終了コードには影響しない）。
    MEMORY.md については、文の数（「。」の数）が4つ以上の項目を
    「詳細混入の候補」（memory-form）として提示する（書き込み時点の判断材料。
    合否の閾値ではない）。
    """
    findings = []
    is_memory = os.path.basename(path.rstrip("/")) == "MEMORY.md"
    for line_no, line in enumerate(raw.splitlines(), 1):
        for m in FIXED_VALUE_RE.finditer(line):
            findings.append({"line": line_no, "kind": "fixed-value",
                             "match": m.group(0), "text": line.strip()[:100]})
        for m in RELATIVE_TIME_RE.finditer(line):
            findings.append({"line": line_no, "kind": "relative-time",
                             "match": m.group(0), "text": line.strip()[:100]})
        if is_memory and line.startswith("- ") and line.count("。") >= 4:
            findings.append({"line": line_no, "kind": "memory-form",
                             "match": f"文の数={line.count('。')}",
                             "text": line.strip()[:100]})
    return findings


# --- メモリ仕分け（allocation）判定テストの関門と表層パターン ---
# 設計正本: memory-allocation-revision-design-20261226.md 第2節・第4節・
# 付録A。判定テスト T0〜T6 の定義文は references/allocation.md が正本。
# ここに置くのは (1) md_edit.py が MEMORY.md 編集で使う書き込み関門と、
# (2) 関門と followup_scan.py の検知信号（memory_allocation_suspect）で
# 共通に使う表層パターンである。パターンは判定の補助であり、最終判定は
# テストの定義文で行う。関門が担保するのはタグの形式（必須・値の範囲）と
# T0／T1 の拒否であり、タグ付けの判定そのものの正しさは担保しない
# （判定の誤りは検知信号と DIC の判断点で拾う）。

ALLOC_TESTS = ("T0", "T1", "T2", "T3", "T4", "T5", "T6")
# T0／T1／T5 に当たった項目の行き先（拒否時に返す案内）
ALLOC_DESTINATIONS = {
    "T0": "書かない（システム側が正本を持つ。正本へのポインタのみ、"
          "毎ターン要る場合だけ可）",
    "T1": "MEMORY.md には書かない（許可・先回りの範囲は先回り設定へ、"
          "手順・ルールは所有スキル／コネクタ文書へ）",
    "T5": "日次ログ／トピックファイルへ移管する（MEMORY.md には残さない）",
}

# 付録A の表層パターンの初版（退避62件と実例からの抽出。allocation.md
# 付録A が正本で、本リストはその写し。育てる場合は両方を揃える）
ALLOC_T1_PATTERNS = (
    "してよい", "を優先", "範囲は", "は対象外", "廃止",
    "のみ行う", "に限る", "しない",
)
ALLOC_T0_PATTERNS = (
    "許可済み", "登録済み",
)


def _item_lines(raw: str) -> list:
    return [ln for ln in raw.splitlines() if ln.startswith("- ")]


def memory_allocation_gate(old_raw: str, new_raw: str, tags) -> list:
    """MEMORY.md 編集の仕分け関門（md_edit.py から使う）。

    追加・変更される項目（新内容に現れて旧内容に無い「- 」行）には、
    出現順に種別タグ（当たったテスト番号 T0〜T6）が必須であり、タグが
    T0／T1／T5 の項目は書き込みを拒否して行き先を返す。削除だけの編集
    （追加・変更される項目が無い場合）はタグを要求しない。
    戻り値: 問題の文字列のリスト（空なら通過）。
    """
    from collections import Counter
    old_counts = Counter(_item_lines(old_raw))
    added = []
    for ln in _item_lines(new_raw):
        if old_counts.get(ln, 0) > 0:
            old_counts[ln] -= 1
        else:
            added.append(ln)
    problems = []
    if not added:
        return problems
    tags = list(tags) if tags else []
    if len(tags) != len(added):
        problems.append(
            "MEMORY.md へ追加・変更される項目には種別タグ（T0〜T6）が必須"
            f"（追加・変更 {len(added)} 件／タグ {len(tags)} 件）。"
            "references/allocation.md の判定テストを固定順に適用し、"
            "--alloc-tag で項目の出現順に付けること")
        return problems
    for tag, ln in zip(tags, added):
        if tag not in ALLOC_TESTS:
            problems.append(f"種別タグが範囲外: {tag}（T0〜T6 のいずれか）")
        elif tag in ALLOC_DESTINATIONS:
            problems.append(
                f"{tag} の項目は MEMORY.md へ書き込まない: {ln.strip()[:60]}"
                f" → 行き先: {ALLOC_DESTINATIONS[tag]}")
    return problems


def memory_allocation_suspects(raw: str) -> list:
    """MEMORY.md の項目のうち T0／T1 の表層パターンを含むものを返す。

    followup_scan.py の memory_allocation_suspect 信号が使う候補抽出。
    表層判定のため誤検知・見逃しを含み、種別の確定は DIC の判断点が担う。
    dict: line/kind（T0 または T1）/pattern/text を返す。
    """
    findings = []
    for line_no, line in enumerate(raw.splitlines(), 1):
        if not line.startswith("- "):
            continue
        hit = None
        for pat in ALLOC_T1_PATTERNS:
            if pat in line:
                hit = ("T1", pat)
                break
        if hit is None:
            for pat in ALLOC_T0_PATTERNS:
                if pat in line:
                    hit = ("T0", pat)
                    break
        if hit is not None:
            findings.append({"line": line_no, "kind": hit[0],
                             "pattern": hit[1], "text": line.strip()[:100]})
    return findings


# 場面ポインタ（T6-b）の表層抽出に使うメモリ系の所在（allocation.md の
# T6 下位判定の段1の列挙のうち、パス形で機械判定できる範囲）
MEMORY_SYSTEM_PREFIXES = ("~/memory/", "~/dreams/alignment/topics/")
# Facts／Preferences の強い形で場面ポインタとみなす指す先の目印
SCENE_STRONG_MARKERS = ("GOAL.md", "tools-reference")
# 「正本」の言明として数えない否定形（「正本ではない」等。参照実在検査が
# 「存在しない」明記のパスを対象外にするのと同じ扱い）
SEIHON_NEG_SUFFIXES = ("ではない", "でない", "の言明なし", "とはしない",
                       "にしない", "ではありません")


def _has_seihon_assertion(line: str) -> bool:
    """行に「正本」の言明（否定形でない出現）があるかを返す。"""
    idx = line.find("正本")
    while idx != -1:
        rest = line[idx + 2:idx + 10]
        if not any(rest.startswith(s) for s in SEIHON_NEG_SUFFIXES):
            return True
        idx = line.find("正本", idx + 1)
    return False


def _pointer_targets(line: str) -> list:
    """行中の ~/ パス参照を出現順に返す（表層抽出用）。"""
    return [_clean_ref(m.group(0)) for m in ABS_PATH_RE.finditer(line)]


def scene_pointer_suspects(raw: str) -> list:
    """MEMORY.md の場面ポインタ（T6-b）混入候補の表層抽出。

    設計 pointer-allocation-design-20261227.md 要素2・要素3。
    followup_scan.py の memory_allocation_suspect 信号（理由コード
    scene_pointer）が使う候補抽出であり、書き込み時点の阻止には
    使わない（注入点2＝監査側の候補抽出の材料という位置づけ）。
    抽出条件は、判定基準（allocation.md の T6 下位判定）の段1・段2の
    機械化できる部分そのものとする：
      (a) Detail Files 節の行のうち、最初の指す先がメモリ系の所在
          （~/memory/ 配下、~/dreams/alignment/topics/）でないもの
      (b) Facts／Preferences 節の行のうち、メモリ系でない指す先を
          「正本」として指す強い形（GOAL.md／tools-reference への言及、
          またはスキル・コネクタ文書へのパス＋「正本」の言明）
    段1で確定する残置行（メモリ系へのポインタ）は抽出対象に含めない
    （正当な残置が毎回候補に上がり続ける形にしないため）。Facts 内の
    弱い形（「正本」の言明を伴わない埋め込みポインタ）は抽出対象外
    （設計 要素3 の限界の明記どおり）。表層判定のため誤検知・見逃しを
    含み、種別の確定は DIC の判断点が担う。
    dict: line/kind（"scene_pointer"）/pattern/text を返す。
    """
    findings = []
    section = ""
    for line_no, line in enumerate(raw.splitlines(), 1):
        hm = HEADING_RE.match(line)
        if hm:
            section = hm.group(1).replace("**", "").replace("`", "").strip()
            continue
        if not line.startswith("- "):
            continue
        targets = _pointer_targets(line)
        if section == "Detail Files":
            if targets and not targets[0].startswith(MEMORY_SYSTEM_PREFIXES):
                findings.append({
                    "line": line_no, "kind": "scene_pointer",
                    "pattern": "(a) Detail Files の指す先がメモリ系でない: "
                               + targets[0],
                    "text": line.strip()[:100]})
        elif section in ("Facts", "Preferences"):
            if not _has_seihon_assertion(line):
                continue
            strong = [m for m in SCENE_STRONG_MARKERS if m in line]
            doc_targets = [t for t in targets
                           if not t.startswith(MEMORY_SYSTEM_PREFIXES)
                           and ("/custom-skills/" in t
                                or "/custom-connectors/" in t
                                or t.endswith("SKILL.md")
                                or t.endswith("CONNECTOR.md"))]
            if strong or doc_targets:
                findings.append({
                    "line": line_no, "kind": "scene_pointer",
                    "pattern": "(b) Facts／Preferences でメモリ系でない"
                               "指す先を正本として指す強い形: "
                               + "、".join(strong + doc_targets),
                    "text": line.strip()[:100]})
    return findings


CHECK_RUNNER = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "check_runner.py")


def run_tool_checks(paths: list):
    """check_runner.py をサブプロセスで実行し、部品結果をファイル別に返す。

    戻り値: (lychee_broken, tool_findings, failure)
      lychee_broken: {path: [{line, ref, detail}]}（参照切れとして合否へ数える）
      tool_findings: {path: [{tool, rule, line, message}]}（候補層の表示用。
        lychee 分も含む）
      failure: 未実施の理由（文字列）。None のとき全部品が実施できた。
    """
    argv = [sys.executable, CHECK_RUNNER] + [os.path.abspath(p) for p in paths]
    try:
        proc = subprocess.run(argv, capture_output=True, text=True,
                              timeout=1200)
    except (subprocess.SubprocessError, OSError) as exc:
        return {}, {}, f"check_runner.py の実行例外: {exc}"
    try:
        sarif = json.loads(proc.stdout)
    except ValueError:
        return {}, {}, ("check_runner.py の出力が解釈できない: "
                        f"{(proc.stderr or '')[:200]}")
    if proc.returncode != 0:
        reasons = []
        for run in sarif.get("runs", []):
            inv = (run.get("invocations") or [{}])[0]
            if not inv.get("executionSuccessful", False):
                name = run.get("tool", {}).get("driver", {}).get("name", "?")
                reason = inv.get("properties", {}).get("reason", "未実施")
                reasons.append(f"{name}: {reason}")
        return {}, {}, "部品の未実施: " + "／".join(reasons or ["不明"])
    lychee_broken = defaultdict(list)
    tool_findings = defaultdict(list)
    for run in sarif.get("runs", []):
        tool_name = run.get("tool", {}).get("driver", {}).get("name", "?")
        for r in run.get("results", []):
            try:
                loc = r["locations"][0]["physicalLocation"]
                uri = loc["artifactLocation"]["uri"]
                line = loc["region"]["startLine"]
            except (KeyError, IndexError, TypeError):
                continue
            message = r.get("message", {}).get("text", "")
            tool_findings[uri].append({
                "tool": tool_name, "rule": r.get("ruleId", ""),
                "line": line, "message": message})
            if tool_name == "lychee":
                lychee_broken[uri].append({
                    "line": line, "kind": "lychee", "ref": message,
                    "detail": "部品 lychee の検出"})
    return lychee_broken, tool_findings, None


def check_file(path: str, ref_check: bool = True) -> dict:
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
        "broken_refs": check_references(path, raw) if ref_check else [],
        "candidates": check_candidates(raw, path),
        "restate": restate_check.check_file(path),
        "structure": structure_check.check_file(path),
        "command_form": [command_form.public_detection(d) for d in
                         command_form.analyze_text(
                             raw, command_form.classify(path))],
        "long_lines": {normalize(l) for l in lines if len(normalize(l)) >= MIN_LINE_CHARS},
    }


def main(argv):
    args = argv[1:]
    ref_check = True
    if "--skip-ref-check" in args:
        ref_check = False
        args = [a for a in args if a != "--skip-ref-check"]
    tool_check = True
    if "--skip-tool-check" in args:
        tool_check = False
        args = [a for a in args if a != "--skip-tool-check"]
    if not args:
        print(__doc__)
        return 2
    results = [check_file(p, ref_check=ref_check) for p in args]
    lychee_broken, tool_findings, tool_failure = {}, {}, None
    if tool_check:
        lychee_broken, tool_findings, tool_failure = run_tool_checks(args)
    if tool_failure is not None:
        print(f"CHECK-RUNNER-FAILED: {tool_failure}")
        return 2
    problems = 0
    ref_problems = 0
    restate_problems = 0
    structure_problems = 0
    for r in results:
        print(f"== {r['path']}: {r['bytes']} B / {r['lines']} lines / bold ** x{r['bold']}")
        for d in r["dup_blocks"]:
            problems += 1
            print(f"   DUP-BLOCK: {d}...")
        for b in r["broken_refs"]:
            ref_problems += 1
            print(f"   BROKEN-REF line {b['line']} [{b['kind']}] {b['ref']}: {b['detail']}")
        if ref_check:
            for b in lychee_broken.get(os.path.abspath(r["path"]), []):
                ref_problems += 1
                print(f"   BROKEN-REF line {b['line']} [lychee] {b['ref']}")
        for c in r.get("candidates", []):
            print(f"   CANDIDATE line {c['line']} [{c['kind']}] {c['match']}: {c['text']}")
        for t in tool_findings.get(os.path.abspath(r["path"]), []):
            if t["tool"] == "lychee":
                continue  # lychee 分は BROKEN-REF として表示済み
            print(f"   TOOL-FINDING [{t['tool']}/{t['rule']}] line {t['line']}: "
                  f"{t['message'][:120]}")
        r_high, r_cand = r.get("restate", ([], []))
        for h in r_high:
            restate_problems += 1
            print(f"   RESTATE line {h['line']} [jaccard {h['jaccard']} / coverage {h['coverage']}] "
                  f"{h['sentence']}  <= {h['corpus_source']}")
        for h in r_cand:
            print(f"   RESTATE-CANDIDATE line {h['line']} [jaccard {h['jaccard']} / coverage {h['coverage']}] "
                  f"{h['sentence']}  <= {h['corpus_source']}")
        for s in r.get("structure", []):
            if s["tier"] == "high":
                structure_problems += 1
                print(f"   STRUCTURE line {s['line']} [{s['kind']}] {s['detail']}")
            else:
                print(f"   STRUCTURE-CANDIDATE line {s['line']} [{s['kind']}] {s['detail']}")
        cf_dets = r.get("command_form", [])
        for d in cf_dets:
            arrow = f" -> {d['after']}" if d.get("after") else ""
            detail = f": {d['detail']}" if d.get("detail") else ""
            print(f"   COMMAND-FORM-CANDIDATE line {d['line']} [{d['kind']}/{d['action']}] "
                  f"{d['before']}{arrow}{detail}")
        if cf_dets:
            cf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "command_form.py")
            print(f"   COMMAND-FORM: 正規化の適用は DIC 第1層の是正適用が担う。"
                  f"その場で是正する場合は次のコマンドを実行する: "
                  f"{cf_path} normalize {r['path']}")
    if len(results) > 1:
        owners = defaultdict(list)
        for r in results:
            for l in r["long_lines"]:
                owners[l].append(r["path"])
        for line, paths in owners.items():
            if len(paths) > 1:
                problems += 1
                print(f"   DUP-LINE across {paths}: {line[:80]}...")
    total = problems + ref_problems + restate_problems + structure_problems
    print(f"result: {'NG' if total else 'OK'} ({problems} duplicate findings, "
          f"{ref_problems} broken-reference findings, {restate_problems} restatement findings, "
          f"{structure_problems} structure findings)")
    standing = [r for r in results
                if r["path"].rstrip("/").split("/")[-1] in ("AGENTS.md", "MEMORY.md")]
    if standing:
        total_items = 0
        for r in standing:
            n = sum(1 for l in open(r["path"], encoding="utf-8").read().splitlines()
                    if l.startswith("- "))
            total_items += n
            print(f"   ITEMS {r['path']}: {n}")
        print(f"   ITEMS total (standing): {total_items} / direction target 100 "
              f"(over by {total_items - 100})" if total_items > 100 else
              f"   ITEMS total (standing): {total_items} / direction target 100")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
