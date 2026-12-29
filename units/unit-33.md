<!-- command-shortnames: audit_state=委譲実行（device.invoke で gadget-notify の system.run を呼び "python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py <引数>" を実行する。VM 上のローカル版は実行しない。到達不可時はフォールバックせず失敗として扱う）; md_write_check=~/workspace/custom-skills/markdown_maintenance/scripts/md_write_check.py -->
## 週次単位：表記圧縮の継続実施と予防策の週次測定
日曜の回に第2部とあわせて実施する。生きた文書から「あってもなくても推論に影響しない記載」を無損失で除去する作業の継続実施と、書く時の作法（references/writing.md）の効果測定を担う。unit-25（圧縮・再構成の観点）と unit-27（推論ノイズ＝内容の誤り・陳腐化）とは対象が異なる：本単位は内容ではなく表記レベルの無駄を扱う。

恒常化の経緯は references/unit-33-reference.md に置く

### 対象範囲（履歴は完全に対象外）
【遂行：文脈／検証：なし】

- 対象は「現在の状態・ルール・手順を保持する生きた文書」だけ：常設ファイル、コネクタ／スキルの現行記述、RUNBOOK の現行手順、GOAL.md の現行部。
- 過去の履歴は一切編集しない：実施記録、日次メモリの過去分、台帳の md 形（rotation-ledger.md、bastion_notes.md 等）、過去の設計・検証の記録、self_improvement の NOTES.md、goals 配下の記録類。
- 1ファイル内に履歴部分と現行部分が混在する場合は現行部分だけを対象にする。境界の判断が割れるファイル・部分は対象外として扱い、その旨を当日の報告に残す。
- プラットフォーム生成物（~/dreams/alignment/derived/ 等）と PROACTIVE_PREFERENCES.md（ランタイム管理）は直接編集しない。
- skill.yaml／connector.yaml に `skill_improvement.managed: true` のある文書は、対象から除外する。内容の主たる書き手は Skill improvement ジョブであり（unit-31「プラットフォームとの分担」）、こちらで圧縮してもジョブの維持で戻り得るため、書き手の競合と労力の重なりを断つ。現行の managed はスキル9件（アカウント登録作法のスキル／基盤運用スキル／端末操作作法のスキル／ログイン作法のスキル／box_browser_best_practices／browser_form_operations／vm_tool_installation／visual_asset_creation／使用量集計。後半5件は2026-12-27 のフラグ拡大による）、コネクタは3件（Cloudflare API のコネクタ文書／GitHub のコネクタ文書／地図のコネクタ文書。2026-12-27 のパイロット。設計は ゴールの作業置き場/markdown-file-maintenance/hidden_files/platform-maintenance-shrink-design-20261227.md 第4節）。managed の指定は各文書の yaml で都度確認し、指定が増えた文書はその時点で対象から外す。先行実施で圧縮した 基盤運用スキル/SKILL.md は managed であり、今後は対象に含めない。

### プラットフォーム自動生成との対応（圧縮基準の前提）
【遂行：文脈／検証：なし】

対応表は references/unit-33-reference.md に置く。圧縮対象の生成元を確認するときに読む。

### 圧縮基準
【遂行：文脈／検証：なし】

- 保持（生成側・推論側が実際に使う信号）：ルール・例外・条件、事実・数値・日付・識別子、決定と訂正、その理由と経緯（現行記述の中にあるもの）、好み、出典・参照リンク、手順のステップ。
- 除去：装飾的な記号・過剰な強調、同じ内容の言い換え重複、推論に効かない接続表現・前置き、役割を終えたメタ記述、ファイル冒頭の自己説明散文（「これは何か」式の節を含む。対象の判定は references/writing.md 項目40が正本とし、機械が読む印は除去しない）、他所が正本の複写（参照形への置き換えは可）。
- 迷ったら残す。事実の要約・統合による情報落ちは圧縮ではない（やらない）。見出し構造は維持する。

### 手順（圧縮の実施）
【遂行：文脈／検証：なし】

1. 対象のバックアップを取る（日付付きフォルダへ一括）。
2. 現行部分だけを編集する。履歴部分に触れた場合はバックアップから原文へ戻す。
3. 前後のサイズ（バイト／行数）と削減率を記録する。
4. 生存確認（必須）：編集前に代表的な load-bearing 項目（ルール・数値・識別子）を抜き出し、編集後に全件が同等に読み取れることを照合する。履歴部分は diff で無編集を確認する。圧縮済みとするのは生存確認が取れたファイルだけとする。
5. 各回の証拠は①削減率（バイト／行数）と②生存確認で情報落ちゼロの2点とし、当日の報告（unit-22 の形式）の本単位の節に出す。

### 予防策の週次測定
【遂行：文脈／検証：md_write_check.pyによる週次測定とその記録／範囲：検証する：重複検出件数と常設ファイルのサイズ推移／検証しない：圧縮判断の妥当性】

- 毎回の実施で、scripts/md_write_check.py を常設ファイル＋当週に変更のあった生きた文書へ実行し、重複ブロック・重複行の検出件数と常設ファイルのサイズ推移を、状態ファイル（audit_state.json）の unit-33 の記録へ残す。測り方の正本は references/writing.md の「効果の測り方」。実行と記録は次の呼び出し形で行う：

```bash
md_write_check ~/AGENTS.md ~/SOUL.md ~/IDENTITY.md ~/USER.md ~/MEMORY.md ~/TOOLS.md ~/PROACTIVE_PREFERENCES.md ~/HEARTBEAT.md <当週に変更のあった生きた文書のパス...>
wc -c ~/AGENTS.md ~/SOUL.md ~/IDENTITY.md ~/USER.md ~/MEMORY.md ~/TOOLS.md ~/PROACTIVE_PREFERENCES.md ~/HEARTBEAT.md ~/workspace/custom-skills/markdown_maintenance/SKILL.md
audit_state get unit-33
audit_state set unit-33 '<その回の unit-33 記録の JSON>'
```

- あわせて、当週分の実施報告と日次ログから、実施報告の3項目（units/unit-22.md）を拾い、種別ごとの実施件数、聞き返し件数と総回数、手戻り件数と帰属項目別の内訳（「割れた」件数と「具体性以外」への帰属を含む）、別経路・中止の件数、種別Cの未記録件数を、状態ファイル（audit_state.json）の unit-33 の記録へ構造化して残す。拾い上げに失敗した週は欠損週として記録し、翌週の回で前週分を拾い直す。率の出し方（累積30件までは件数と事例のみ、以降は adjusted Wald 法の95%信頼区間を併記）と改訂条件への接続は references/writing.md「具体性の基準」の「定量的な測り方」が正本。3項目の記録が4週連続で残らなかった場合は、集計と κ 測定を止め、その旨と理由を報告する（巻き戻し条件。正本は設計 ゴールの作業置き場/markdown-file-maintenance/hidden_files/concreteness-measurement-design-20261223.md）。
- 検出件数が増えていれば、書く時の作法が効いていない兆候として当日の報告に出す。
- あわせて、コマンド正規形について、scripts/md_write_check.py／scripts/md_audit_scan.py の COMMAND-FORM-CANDIDATE の件数と、当週の DIC 第1層の是正適用件数・未是正件数を unit-33 の記録へ残す。あわせて規則の照合を行う：command_form.py の kind 一覧（`rules` の出力）と短縮化計画の規則見出し（A1・A2・A3・B1・B2）を突き合わせ、`rules --check-plan` で計画の規則節ハッシュを突き合わせる。不一致があれば是正適用を止めて当日の報告に出す（是正適用の段そのものにも適用冒頭の前段ゲートがある。references/audit-two-layer.md が正本）。あわせて、前提ゲート（短縮化の実施完了）の充足状態を記録へ残す（判定方法は設計 ゴールの作業置き場/markdown-file-maintenance/hidden_files/command-form-mechanism-design-20261225.md の前提条件節が正本）。実行は次の呼び出し形で行う：

```bash
~/workspace/custom-skills/markdown_maintenance/scripts/command_form.py rules
~/workspace/custom-skills/markdown_maintenance/scripts/command_form.py rules --check-plan
```

- あわせて、同じ実行で出る既定の言い直しの検出（RESTATE＝確度高／RESTATE-CANDIDATE＝候補）の件数と、当週に除去した言い直しの件数を unit-33 の記録へ残す。
- あわせて、md_audit_run.sh の同じ実行で出る textlint の検出について、scripts/md_audit_scan.py の出力の textlint_summary（ルール別件数と合計）を unit-33 の記録へ残す。記録の形は `textlint: {total: <合計>, by_rule: {<ruleId>: <件数>, ...}}` とし、検出の無い週は total 0・by_rule 空で残す（欠損週と区別する）。textlint の検出は候補層であり（終了コードへ影響しない）、件数の増減は文体・表記の作法が効いているかの兆候として当日の報告で扱う（判定は文脈側）。
- あわせて、ファイル冒頭の自己説明散文について、固定形の見出し「## これは何か」の残存件数を数え、unit-33 の記録へ残す（物差しは references/writing.md の書く時の作法・項目40。数える対象は常設ファイルとスキル／コネクタ文書とし、固定形の見出しの件数だけを数える。散文の自己説明性の判定と除去は圧縮基準の段が担う）。実行は次の呼び出し形で行う：

```bash
grep -rn --include='*.md' --exclude-dir=tests '^## これは何か' ~/AGENTS.md ~/USER.md ~/MEMORY.md ~/HEARTBEAT.md ~/PROACTIVE_PREFERENCES.md ~/workspace/custom-skills ~/workspace/custom-connectors | wc -l
```

確度高として挙がったものが監査・実施の判定で非該当と続く場合は、検出器（scripts/restate_check.py）の閾値の見直し対象として当日の報告に含める（物差しは references/writing.md の書く時の作法・項目32）。
- あわせて、当週に変更のあった生きた文書のうち先頭ブロックの対象になるもの（references/writing.md の書く時の作法・項目13の対象）について、先頭ブロックだけを読んで結論・目的・どうなるかを復唱できるかを点検し、復唱できない文書を未達として状態ファイルの unit-33 の記録へ残し、当日の報告に出す（作法の正本は references/writing.md の書く時の作法・項目12〜項目19）。
- あわせて、全カスタムスキルの SKILL.md と全カスタムコネクタの CONNECTOR.md のトークン数を scripts/token_count.py で測り、unit-33 の記録へ残す。SKILL.md／CONNECTOR.md のサイズの判定基準はトークン数のみとし（物差しの正本は connector_authoring references/standards.md「SKILL.md／CONNECTOR.md のサイズの目安」）、バイト数・行数は推移の記録（参考値）として残すが判定には使わない。あわせて、スキル markdown_maintenance の SKILL.md 本体のバイト数を測り、unit-33 の記録へ残す（分離前 24,881バイト → 分離後 12,117バイト）。P3（恒久ルール節の references/permanent-rules.md への分離）の効果は、このサイズの推移と unit-12 の自タスク系統総量の前後比較で判定し、発火回数の実測が取れていない段階では「削減バイト×発火回数」の概算で効果を述べない（反証レビュー指摘 M2）。巻き戻し条件：分離後に自タスク系統の入力が分離前の日曜回ベースライン（20,907,059）より増えた状態が2回の日曜回で続いたら、読みの往復の増加がサイズ削減を上回ったとみなし、恒久ルール節の SKILL.md への復帰を検討して報告する。

- あわせて、コンテキスト固定層の監査を scripts/fixed_layer_audit.py で実行し、結果（F1 のファイル別トークンと合計、未注記の大きなポインタ先の WARN、到達性の不達）を unit-33 の記録へ残す。基準値と予算の唯一の置き場は scripts/fixed_layer_baseline.json とし、判定はスクリプトの終了コード（NG があれば 1）で機械的に行う。NG が出た週は、増えたファイルと増分を当日の報告で表面化する（固定層の再増殖の検出が目的であり、圧縮の実施判断は文脈側）。基準値の更新は、レビュー済みの組み替え等の意図的な変更のときにだけ行い、旧値・新値・理由を unit-33 の記録へ残す。設計の正本は ~/workspace/context-branch-reading-rollout-record-20261229.md。実行は次の呼び出し形で行う：

```bash
~/workspace/custom-skills/markdown_maintenance/scripts/fixed_layer_audit.py
```

- あわせて、被覆検出器の統合実行 `~/workspace/tools/coverage_runner.py` を実行する（設計の正本：~/workspace/coverage-by-derivation-design-20261229.md §2.4）。本ランナーは台帳 API 棚卸しの導出キャッシュの更新、面B 迂回走査の単独実行、固定層監査（上の段）と候補の導出チェック（未分類候補の表面化）、面A 定義監査をまとめ、各検出器の最終実行を ~/workspace/tools/coverage-health.json へ記録する。未分類候補が出た週は、分類（F1 へ追加／registry へ分類追加／候補母集団の定義からの除外）の行き先を unit-33 の記録へ残す。検出器の陳腐化・不在の表面化は followup_scan の coverage 系シグナルが担うため、本単位では health の鮮度そのものは扱わない。実行は次の呼び出し形で行う：

```bash
~/workspace/tools/coverage_runner.py
```

- あわせて、Gadget ホスト2台（gadget-main／gadget-notify）の system.run 消費を週次で集計し、unit-33 の記録へ残す（使い分け戦略の観測点。正本は Gadget のコネクタ文書 details/host-operations.md「観測と見直しの発番」節）。集計は各ホストの musegadget デーモンの journal の3種の行（invoke 開始行／executor 開始行／「system.run ok ... in N ms」行）から、過去7日分について invoke 数、所要 p50／p95、同時実行の時間占有（4本占有の合計秒数と単一エピソードの最大）、キュー待ち（executor 開始時刻−invoke 開始時刻）を取る。あわせて gadget-notify の台帳委譲（watch_due／audit_state／line_timing_append の委譲 invoke）の件数と所要 p95 を分けて取る。見直しの発番条件は (a) 4本占有が週300秒超、または単一エピソードで4本占有が120秒超 (b) gadget-notify の委譲 p95 が2秒超の週が2週連続、のいずれかとし、当たった週は当日の報告で表面化し、配分見直しをメインへ発番する。初週はベースライン構築として扱い、発番条件の判定には使わない。閾値の導出（ベースライン週換算 約60秒の約5倍）と成否の判定（委譲の失敗・遅延の不在＋invoke 件数の連続性＋役割混入の不在）は host-operations.md が正本。

### この単位で捕まえられないもの

- 生成側の品質そのもの（③の照合は初回1回のスポット確認であり、生成のたびの劣化は見張らない）。
- 言い換えに見えて機微を含む記述（意味の差分が読み取れるもの）は圧縮対象にできない。基準の「迷ったら残す」側に倒れるため、削減率は構造的に小さくなる。
- 現行と履歴の境界が引けないファイルは対象外のままであり、その分の肥大は本単位では解消しない。
