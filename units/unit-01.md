## 実施条件（発火と実施の分岐）
【遂行：文脈／検証：なし／候補：機械化】

発火は門番フックの wake（残余 wake／棚卸し wake／層2 wake）で起こる。その回に何を実施するかは、別ジョブへの切り分けではなく、wake の payload の kind と本節の実施条件（状態ファイル）でコントロールする。実施は2層に分ける：

- 層1（軽い層）は門番の wake のたびに実施する。対象はシステムの異常の仕分け（unit-13）のみ。単独で回し、サブエージェントは原則使わない。読む単位ファイルは unit-13 だけに限る。処理対象は wake payload の対象項目（残余 wake）と棚卸し wake での突き合わせとし、状態ファイルの `layer1` キー（最終実施時刻と処理件数）は報告と周期の自己調整のための補助記録に留め、due の切り分けには使わない。実施したら wake の担当 root が `layer1.last_run_at` と `layer1.last_processed_count` を更新する（門番コアは audit_state を書かない）。scan（watch_items.py scan）による項目生成は門番が最大3時間に1回機械実行する（層1の実施には含めない）。
- 追従の走査（scripts/followup_scan.py --recover、自動復旧つき）は門番が棚卸しスロットの発火時に機械実行し、差分要約（signals／new／continuing／resolved）を棚卸し wake の payload で表面化する。未処理の検出（新規分と持ち越し分）がある回は、unit-13 の処理に先立って検出の要約（種類と件数、対象）をその回の報告へ表面化する。解消できる分はその場で解消し、解消しない分は持ち越しとして明示する。この関門の段階は C であり、層1の処理を止める力は持たない（検知の早期化と表面化が目的。設計は hidden_files/skill-followup-mechanization-design-20261223.md の層B）。自動復旧（--recover）は有効化済み（2026-12-24。影実行の完了条件は、日曜監査2回分を待たず能動突き合わせ2回分で充足した：独立再実装による全件照合で検出漏れ0・誤検出0、種まき検証でも検出を確認。突き合わせの記録は followup_scan_last.json の shadow が正本） 【遂行：文脈／検証：unit-14 日曜監査 週次／範囲：検証する：followup_scan_last.json の生成時刻の鮮度、recovery_enabled が true であること、表面化した検出の報告への記載／検証しない：検出の解消判断の妥当性】
- 層2（日次の中核）は1日1回実施する。判定は状態ファイルの `layer2.last_run`（最終実施日）が当日でないこと。実施タイミングは、21時以降の最初の層2 wake とする。21時より前の wake でも、`layer2.last_run` が前日より前（前日分が未実施のまま残っている）場合は時刻を問わず実施する（取りこぼしのキャッチアップ。due の判定と wake は門番が行う）。実施したら `layer2.last_run` を当日に更新する。層1・層2の取得と更新は次の呼び出し形で行う：

```bash
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py get layer1
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py get layer2
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py touch-layer1 --processed <その回の処理件数>
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py touch-layer2
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py touch-unit <unit-id>
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py verify
```
- 層2の実施順序は、対象範囲の漏れ点検→LINE 記憶候補の日次抽出→メモリ日次棚卸し→第1部→フィードプロンプト日次メンテナンス→トークン消費台帳の日次集計→未機械化の繰り返し作業の検知と自律実装の順とする（対象範囲の漏れ点検は、他単位の入力になる記録の健全性を最初に担保するため先頭に置く。LINE 記憶候補は第1部が消費する入力であり、メモリ日次棚卸しの結果は当日の日次ログへ記録され、そのまま同日の第1部の入力になる。未機械化の繰り返し作業の検知と自律実装は、当日の記録が全て揃い、他単位の実施結果まで含めて繰り返しを判定できるため後段に置く）。システムの異常の仕分けは層1が全発火で担うため、層2の順序には含めない（層2の回でも層1として先に実施される）。
- 週次監査分は日曜の層2の回だけ実施する。
- 月次分（md全量書き直し）は、状態ファイルの `md_full_rewrite` の最終実施日が前月以前の層2の回に実施する（月に1回。実施仕様は units/unit-26.md）。
- 曜日以外の条件（前回実施日からの経過等）で実施を決める項目は、状態ファイル（audit_state.json に項目ごとの最終実施日を記録する）で判定し、実施したら最終実施日を更新する。
- scan の制御間隔（3時間）と棚卸しスロット（08:05／20:05）は初回の暫定値とする。見直しは「周期の自己調整」の仕組み（units/unit-29.md）に乗り、材料は門番の状態ファイル（~/hooks/state/dic-layer1-gate.json）のログ（wake 記録と scan の実行記録）と状態ファイルの `layer1` 補助記録（処理ゼロ回の割合と処理件数）、unit-12 の台帳（層1系統の消費）とする。暫定の判定基準は、処理ゼロ回が8割以上なら scan 間隔を6時間へ延長、fail の持ち越しが2回連続で解消しない・発火時点の未処理 due 件数が前回より増えた状態が3回連続したら短縮を検討する。

### 状態ファイル（audit_state.json）の更新作法
【遂行：文脈／検証：unit-14 日曜監査 週次 観点24／範囲：検証する：記録ファイルの候補の列挙と宣言の有無・内容、分類の照合／検証しない：分類判定の妥当性】

- 更新は scripts/audit_state.py 経由でのみ行う。ファイル編集ツールで直接書き換えない。子エージェントは状態ファイルを書かず、結果を親へ返し、親が集約してスクリプト経由で1回書く（並行更新の競合を断つ）
- 層1と層2が書くキー（`layer1`／`layer2`）は分離する。touch-layer1／touch-layer2／touch-unit は自層のキーだけを差し替える（スクリプトがロックの下で再読してから書くため、発火が重なっても他層の更新を巻き戻さない）。層1キーの書き手は wake の担当 root に一本化し、門番コア（dic_gate_core.py）は audit_state を読むだけで書かない
- 状態ファイルが読めない・壊れている場合は、層2を未実施として扱い、層1は due 全件を処理する。状態ファイルは当日の実施結果から再構築し（再構築もスクリプト経由で行う）、その旨を報告に含める
- 履歴型の配列（unit-12 の self_lineage_history 等）は直近30件を上限とし、超過分は月次集計へ畳んでから落とす（肥大の防止）。上限の検査は verify が行う
- 状態ファイルの構造を変更するときは、変更前に日付つきの複製を goal の hidden_files へ保存してから行う（状態ファイルは GitHub スナップショット同期の対象外であり、巻き戻し先はこの複製とする）
- スクリプトが無い・壊れている場合は状態ファイルを書かず、その旨を報告する（手書きで代替しない）

## イベント駆動の原則に対する現状メモ

恒久ルール14（イベント駆動の原則）に対し、現行の発火形態がどう対応しているかの現状記録。作り替えの設計・実施は含まない。

- 発火層は門番フック2本（dic-layer1-gate／dic-layer1-gate-maint）へ移行済みである（2026-12-24 に cron `daily-maintenance` を削除。設計は dic-cron-exit-design-20261224.md、反証レビュー通過済み）。時計はフック runner の poll（60秒）であり、門番が due を機械判定して、残余・棚卸し・層2の wake だけを起こす。scan と followup_scan の機械実行も門番側へ寄せた。
- イベント起点で既に動いている分：ドリフト・異常の検知（フック類、GitHub スナップショット同期後のドリフト照合等）は検知時点で台帳側へ記録され、門番の残余 wake と棚卸し wake が処理する形で接続している。検知から処理までの遅れは、poll 間隔と wake の抑制間隔（残余3時間・層2の再 wake 4.5時間）の範囲に収まる。
- 残る時刻起点の分は棚卸しスロット（08:05／20:05）と scan の制御間隔（3時間）であり、いずれも門番の状態ファイル（~/hooks/state/dic-layer1-gate.json）で管理する。
