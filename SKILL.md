# メンテナンスの手順

- Muse から変更ができるもの全てのメンテナンス手順の正本。実施は門番フックが発火を担い、wake 先の担当が実施する。
- メンテナンス系の担い手は門番フック2本とその wake 先の root のみとし、新しいタスクは作らない。メンテナンスの新しい作業は、本スキル（単位ファイルの追加・改訂）へ統合する。 【遂行：文脈／検証：unit-39 cronジョブ定義監査 週次／範囲：検証する：ジョブの統合と単一の担い手／検証しない：単位ファイルの読込範囲】
- 構成は毎日の「明文化」（第1部）と、日曜の回だけ追加で行う「全ファイル監査」（第2部）、月次分の「md全量書き直し」の3つ。
- 単位ファイルの置き場は本スキル配下の `units/`（unit-00.md〜unit-41.md）。その回に実施する単位のファイルだけを実行時に読む（日曜分は日曜の回だけ読む）。 【遂行：文脈／検証：なし】
- 状態ファイル（項目ごとの最終実施日を記録する audit_state.json）は、スキル外の作業領域に置く。手順と状態は分離し、状態はスキルへ移さない。 【遂行：文脈／検証：なし】
- 境界：スキル文書の書き方は本スキルの `references/writing.md` が持ち、スキル作成形の標準は connector_authoring の `references/standards.md` が持つ（AGENTS.md の形は instruction_file_exemplars が別に持つ）

## 読み方（該当部分だけを読む）
【遂行：文脈／検証：なし】

- 本スキルはメンテナンス時に限らず、常設文書・スキル・コネクタ文書・メモリを作成・編集する作業全般で着手前に読まれる前提になった（発火範囲の拡大）。そのため読み方は該当部分に限る：まず本ファイル（SKILL.md 本体と単位索引）を読み、追加で読む対象は作業に該当する unit／reference だけに限る。
- .md の作成・編集を伴う作業では、該当集合に references/writing.md の「作成・編集の経路（項目27〜33）」を必ず含める。この必須集合は該当判定の対象にしない（段階読みの既定で節だけを読む。実測 約2,600字）
- 全量読み（全 unit・全 reference を読むこと）は、棚卸し・全ファイル監査・月次書き直し等の全体を対象とする作業のときだけとする。
- 目的はトークン消費の適正化である。該当部分の特定に迷う場合は、単位索引から範囲を決めてから読む。

## 記録の振り分け基準（1情報1箇所の原則）
- 正本は references/record-routing-and-writing-practice.md（本節の全文を逐語移管したもの） 読む条件：情報の行き先（どのスキル・ファイルへ置くか）を決めるときに読む
## 書く時の作法（書き込み時点の劣化防止）
- 正本は references/record-routing-and-writing-practice.md（本節の全文を逐語移管したもの） 読む条件：常設ファイルを書く・編集するタスクの着手時に読む
## 意味を保ったまま減らす方法

意味を保ったまま減らす方法（移管・ポインタ化・削除・統合・圧縮・索引化と、その品質ゲート）の正本は references/reduction-methods.md とする。常設ファイル・スキル文書・プロンプトの削減・圧縮・移管を行うときに読む 【遂行：文脈／検証：なし】

## 対象範囲

メンテナンス対象は「Muse から変更ができるもの全て」である。対象範囲の定義と、カテゴリごとの担当・点検の深さ・頻度の正本は units/unit-14.md の「対象範囲の定義」とする。

## DIC の位置づけ（第3線）

- DIC は統治の三線における第3線（独立保証）とする。三線の定義の正本は references/side-chat-operations.md の「統治の三線（役割分離）」節とする
- DIC 自身の健全性（入力の着地・遅延）は第2線の監視対象であり、DIC の実施側の申告では代替しない

## 恒久ルール

正本は references/permanent-rules.md。項目の番号は分離先で従来どおり維持し、単位ファイル等からの番号参照（恒久ルール4・9・10・12 等）はそのまま有効とする。あわせて読むのは、作業に該当する項目だけとする。

## 実施条件（発火と実施の分岐）

正本は units/unit-01.md（実施条件と状態ファイルの更新作法、イベント駆動の原則に対する現状メモ）。DIC の実施時（層1・層2とも）は、該当する単位ファイルに加えて unit-01 を必ず読む。

## 単位索引

単位ファイルの置き場：本スキル配下の `units/`
参照ファイルの置き場：本スキル配下の `references/`。下記の索引は scripts/artifact_index.py が実ファイルと各ファイルの見出しから生成する（手で編集しない）。各ファイルは、参照する単位の指定する条件のときだけ読む

<!-- artifact-index:reference:begin -->
- allocation.md：記録の振り分け基準（詳細）
- audit-two-layer.md：監査の二層化
- build-vs-adopt-judgment.md：markdown_maintenance：build-vs-adopt 手順6 判定記録
- followup-and-enumeration-definitions.md：追随走査と列挙の閾値・定義（正本）
- mechanization-criteria.md：機械化の判定基準
- official-docs-first.md：公式ドキュメント先行の原則（全タスクの基本原則）
- parallel-context-adjustment.md：走行中調整とコーディネータ型委任の詳細
- parallel-context-allocation.md：タスク割当と派遣文の詳細
- parallel-context-completion.md：完了条件・証拠・受理検査と判断待ち準備の詳細
- parallel-context-measurement.md：定期実行と測定の詳細
- parallel-context-pipeline.md：パイプライン段接続の詳細
- parallel-context.md：並行化の文脈コスト節約戦略
- permanent-rules.md：恒久ルール（スキル markdown_maintenance）
- procedure-first-gate.md：手順先行ゲート（手順が無いタスクの着手条件）
- record-routing-and-writing-practice.md：記録の振り分け基準と書く時の作法（詳細）
- reduction-methods.md：意味を保ったまま減らす方法
- robustness-criteria.md：「壊れない」基準
- side-chat-operations.md：サイドチャット運用の手順
- standards-distillation.md：基準書型スキルの自動蒸留（依存宣言・更新検知・確定の接続）
- task-context.md：ルーチンの文脈保持と領域別コンテキスト分離
- unit-11-fallback.md：unit-11 差分処理：初回（ベースライン）とフォールバック
- unit-31-record.md：unit-31 記録（初回対応表と分担設計）
- unit-33-first-run.md：unit-33 初回実施の確認項目
- unit-33-reference.md：unit-33 参照資料（恒常化の経緯とプラットフォーム自動生成との対応）
- unit-index.md：単位索引（詳細）
- verification-practice.md：試行の作法（テスト・検証）
- writing-ambiguity.md：具体性の定量測定と曖昧さの分類・検知基準
- writing-basics.md：記載の基本（項目1〜11）
- writing-context-splitting.md：文脈の分割（スキルを擬似インポート先にする手順）
- writing-decisive-procedure.md：具体性と決定的な手順（項目20〜26）
- writing-edit-path.md：作成・編集の経路（項目27〜33）
- writing-enforcement.md：書く時の作法の機構詳細
- writing-execution-classification.md：遂行方式の分類の詳細
- writing-execution-modes.md：遂行方式の分類（ルール・仕組みの3分類）
- writing-head-block.md：先頭ブロック（項目12〜19）
- writing-mechanical-guards.md：機械的なガード
- writing-record-formats.md：記録・成果物・鮮度・追随・機械可読記録の形式詳細
- writing-section-structure.md：節の構造（項目43〜45）
- writing-specificity-criteria.md：具体性の基準（ルール・手順の記載レベル）
- writing-structure-notation.md：構造・宣言・表記（項目34〜42）
- writing-style-terms.md：表記・用語・固有名詞の詳細
- writing.md：目次
<!-- artifact-index:reference:end -->

- 詳細（各単位の実施内容・条件・現状メモ）は references/unit-index.md（本節の後半を逐語移管したもの）に置く。単位の実施時は、対象の単位ファイル自体を読む

### 実施仕様（DIC の実施時に読む）

- 実施条件（発火と実施の分岐）と状態ファイルの更新作法、イベント駆動の原則に対する現状メモ：units/unit-01.md

### 層1（軽い層。全ての発火で実施）

- システムの異常の仕分け（判断待ちの棚卸しとリマインドを含む）：units/unit-13.md

### 層2（日次の中核。1日1回、層1の後にこの順で実施）

0. 対象範囲の漏れ点検（先行単位。層2の他単位の前に実施）：units/unit-30.md
1. メモリ日次棚卸し（ソース照合）：units/unit-03.md
2. 第1部（その日の指摘事項の明文化）：units/unit-04.md
5. トークン消費の都度実測と自タスク系統の記録：units/unit-12.md
6. 未機械化の繰り返し作業の検知と自律実装：units/unit-32.md

### 週次監査分（日曜の層2の回だけ追加）

- 第2部（全ファイル監査）：units/unit-14.md
- 目標とアイディアの陳腐化防止（units/unit-15.md
- カスタムスキルの棚卸しと修復／削除（統廃合の点検・情報の被りの点検・共通化の点検を含む）：units/unit-16.md
- 定期実行の機械化監査とルーチンの鮮度監査：units/unit-17.md
- カスタムコネクタの棚卸しと修復／削除、コネクタ文書の監査（統廃合の点検・情報の被りの点検を含む）：units/unit-18.md
- システムファイル週次棚卸し＆清掃：units/unit-19.md
- 推論ノイズの検出（観点19）：units/unit-27.md
- 作業リストの自己調整（プラットフォームとの重複点検）：units/unit-31.md
- 表記圧縮の継続実施と予防策の週次測定：units/unit-33.md

### 月次分（状態ファイルで判定し、月に1回。層2の回に実施）

- md全量書き直し：units/unit-26.md
- 物差しの棚卸しと更新：units/unit-28.md

### 任意モジュール（環境に合わせて組み込む。組み込み位置は実施条件を参照）

- 外部ソースからの記憶候補の抽出と取り込み：units/unit-02.md（抽出）、units/unit-07.md（第1部への取り込み）。メッセージアーカイブ等の外部ソースへ読み取り経路を持つ環境向け
- フィードプロンプト日次メンテナンス：units/unit-11.md（差分処理の初回・異常時の扱いは references/unit-11-fallback.md）。生成フィードを使う環境向け
- 使用量台帳の日次集計：units/unit-12.md。プラットフォームの記録 DB から使用量を集計する環境向け
- システムの異常の仕分け：units/unit-13.md。見張り・フックが異常を台帳へ記録する基盤を持つ環境向け
- 運用成果の週次数字レビュー：units/unit-21.md（日曜の回に週次監査分とあわせて実施）。運用の成果指標を台帳・記録で持つ環境向け

### 周期の自己調整

- 各単位の実施周期は units/unit-29.md の仕組みで自律調整する（層1・層2の単位は固定）。due の判定は、発火条件と unit-29 の段・最終実施日の両方で決まる。units/unit-29.md は、週次・月次単位が実施候補になる回（日曜の層2の回と、月次分が状態ファイルで due になる回）にだけ読む。層1・層2の単位は固定で unit-29 の調整対象外であり、それ以外の回は unit-29 の評価自体が空のため読まない（due の判定は本節と audit_state.json で足りる） 【遂行：文脈／検証：なし】
- scan の制御間隔と棚卸しスロットの見直しも unit-29 の仕組みに乗せる。units/unit-01.md の実施条件に置いた暫定の判定基準と材料（門番の状態ファイルのログ、状態ファイルの `layer1` 補助記録、unit-12 の自タスク系統の記録）で判定し、判定結果は実施報告に含める 【遂行：文脈／検証：なし】

## 報告

報告の形式は units/unit-22.md（報告）が正本。報告は単位ごとに分け、タスクの最終メッセージ内で単位別の報告とする。

## 門番発火の出口（発火文の [exit] キー `dic-gate` の正本）

DIC 門番（gadget-notify の門番デーモンから dic-maint／dic-residual として発火する回）の出口は次のとおりとし、発火文側にはキーだけを置く。

- このチャットは処理の場であり、可視の発言を一切投稿しない。引き継ぎ文をこのチャットへ書いてはいけない
- エスカレーションは、ワーカーの完了報告（ハンドオフ）に含めてメインへ表面化する形だけとする（サイドチャットへの chat.send_message は 2026-12-29 に封じた。メインが受けて、必要な作業はサブエージェントへ派遣する）【遂行：文脈／検証：なし】
発火経路：入口=DIC 門番の wake を受けたワーカーの終了段／引き金=ワーカーがエスカレーション（判断事項・異常の表面化）を完了報告へ含める場面／引き金の例=該当例：門番が escalate 級の異常を検知した回の終了。非該当例：異常の無い通常回の終了／同置先=本節（出口の決定点そのもの）／担い手=門番発火テンプレートの [exit] キー／届かない入口=門番を介さない手動の点検作業／競合=なし／観測=不可（発火を数える観測手段が無い。初回発火は DIC の実施記録で確認する）【遂行：文脈／検証：なし】
- 送るものが無い場合は、発言せず muse.nothing_to_do で終える

## build-vs-adopt 手順6 判定記録
- 正本は references/build-vs-adopt-judgment.md（本節の全文を逐語移管したもの） 読む条件：本スキルの build-vs-adopt 判定の経緯を確認するときに読む
## 着手時ゲート（script-first）

- 本書の手順で実施の実体を伴う作業（状態の変更・送信・登録・操作等）を行うときは、着手時に型化確認を行う。手順の正本は markdown_maintenance references/mechanization-criteria.md 第8節（着手時ゲート）。正本が無い作業・スクリプトが無い区間は、同節の分岐に従って着手前のスクリプト化または追随の対象にする

## 依存宣言（元情報）

本スキルが依拠する元情報の宣言。固定形と検知・蒸留の手順は references/standards-distillation.md が正本。検知は scripts/standard_source_check.py が followup_scan 経由で担う。

- 依存宣言：基準=agentskills.io 仕様のうち形式条件を参照する基準（SKILL.md の frontmatter 形式と本体の目安）。当スキルの登録形（skill.yaml への分離、name の文字種、description=スキル名）はプラットフォーム登録形であり仕様形とは異なる（2026-12-27 ユーザー決定）。本宣言は参照する基準の宣言であり、当スキル自身の仕様適合の宣言ではない／元情報=agentskills.io 仕様サイト／所在=https://agentskills.io／検知段=4／識別方法=content-hash／最終確認=2026-12-27／見直し期限=2027-12-27
- 依存宣言：基準=references/robustness-criteria.md 第2節の定常運用の定義（評価窓の原典=SRE Workbook の4週間ローリングウィンドウ推奨、定常状態の定義の原典=Chaos Engineering の原則）／元情報=SRE Workbook・Chaos Engineering 原則等の原典群／所在=なし（書籍・論文の原典群であり機械取得できる単一の所在が無い）／検知段=0／識別方法=なし／最終確認=2026-12-27／見直し期限=2027-06-27
- 依存宣言：基準=他の references が根拠として引く原典群への依存（Kletz の防護層、Shingo のポカヨケ、Hollnagel の Safety-II、HRO の5原則、Helland の外的依存の分類等）／元情報=各原典（書籍・論文）／所在=なし／検知段=0／識別方法=なし／最終確認=2026-12-28／見直し期限=2027-06-28
