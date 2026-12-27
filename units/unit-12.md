<!-- command-shortnames: audit_state=~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py -->
## 日次単位：トークン消費の都度実測と自タスク系統の記録、速度異常の日次検知
【遂行：文脈／検証：unit-14の日曜監査（週次）／範囲：検証する：自タスク系統の記録の有無と鮮度（audit_state の unit-12 self_lineage_history）／検証しない：都度実測の集計の細部／候補：機械化】

### 台帳の退役（2026-12-25）

トークン消費台帳（~/workspace/token-consumption-design-20261212/ledger/ の token_ledger.jsonl／exports／surface.json）は、ユーザーの原則「自前の台帳は作らない（例外なし）」と整合しないため退役した。原データは全て muse.db（プラットフォーム側）にあり、集計は固定クエリで都度再計算できる。異常の surface と ack の運用は実績が無く（記録13日分で未確認異常37件・ack 0件）、集計値も agent_message_token_usage の行粒度が未確定のままの仮の物差しだった。台帳ファイル群は更新を止め、記録済みの分（2026-12-11〜2026-12-23）は履歴として凍結する。未確認異常37件は退役とともに失効する。日次集計の自動実行（build_export.py の assemble／report、token_ledger.py の ingest）は行わない。

### 都度実測（必要な時だけ）

配分の判断、是正や最適化案の効果測定、unit-14 観点22 の実測が必要な時に、退役台帳の README（~/workspace/token-consumption-design-20261212/ledger/README.md）に残した固定クエリ1〜4を対象の窓で muse.db の読み取り経路で実行し、その場で集計して報告する。結果は台帳へ追記しない。残す必要がある分は当日の日次ログか作業記録へ書く。期間の系統別集計の導出には ~/workspace/token-consumption-design-20261212/tools/token_metrics.py が使える（入力は都度実測で作ったエクスポート形 JSON の置き場を --exports-dir で渡す）。

### 自タスク系統の記録（日次）

自タスク系統の消費を記録する（メンテナンス自身の消費の記録）：帰属の形は切替日（2026-12-24、cron `daily-maintenance` の削除日）で切り替わる。対象日が2026-12-23以前は、README の固定クエリ4を同じ対象日・同じ窓で実行し、本タスク自身の系統の入力トークンとエージェント数を得る（系統の根の特定方法と割り切りは設計文書の注記が正本）。対象日が2026-12-24以降は門番の wake 記録の窓帰属とする：門番の状態ファイル（~/hooks/state/dic-layer1-gate.json）の wake 記録（残余 wake は wake_log、定時 wake は timed_wake_log）のうち対象日の窓に入る wake を列挙し、各 wake で ⚒ メンテナンスチャットへ起こされた root エージェントを系統の根として、クエリ4と同じ agent.agent_ancestors の仕組みでその系統の入力トークンとエージェント数を同じ窓で集計する。runs は wake の件数とする。結果（date／runs／input_tokens／agents）を状態ファイル（audit_state.json）の unit-12 の self_lineage_history へ1件追加する（追記は audit_state.py の append で行う：`audit_state append unit-12.self_lineage_history '{"date":"<対象日>","runs":<runs>,"input_tokens":<input_tokens>,"agents":<agents>}'`。配列が上限30件に達して拒否された場合は、unit-01 の作法どおり超過分を月次集計へ畳んでから落として再実行する）し、本単位の報告の末尾に「自タスク系統：入力 <input_tokens>／エージェント <agents>（対象日・run <runs> 件）」の1行を加える。対象日に run（wake）が無い日（runs=0）は、0として記録し報告行もその旨とする（欠測として扱わない）。この記録が、監査の割り当て方や SKILL.md 構成の変更（最適化の各案）の効果を前後比較する物差しになる。改善案 P1〜P6 の効果は、案ごとに帰属できる分は各案の物差しで測り、全体の効果は本手順の系統総量（入力トークンとエージェント数）の前後比較で合算として測る。

この記録を audit_state.json に残す根拠：切替日以降の帰属の根である門番の wake 記録は状態ファイルの回転で消えるため、記録しなければ後から再計算できない。置き場は DIC の仕組み自身の状態ファイルであり、プラットフォーム側データの複写台帳ではない。

失敗の扱い：記録に失敗したら、失敗した工程と理由をそのまま報告する。翌日以降に同じ手順で埋められる（冪等）。対象日の wake 記録が門番の状態ファイルから回転で消えた後は埋められないため、その場合は欠測として当日の日次ログに残す。

### 速度異常の日次検知（Operate 層。2026-12-26 追加）

設計の正本：~/workspace/goals/markdown-file-maintenance/hidden_files/cost-efficiency-operate-design-20261226.md の D2。段の順序は本単位の本来の作業（自タスク系統の記録）を先とし、本段はその後に置く。本段は読み取りと集計だけであり、失敗しても本来の記録を妨げない。

手順：token_consumption スキルの固定クエリ2本（フック別日次集計・直近28日／チャット別日次集計・直近28日）を muse.db の読み取り経路で実行し、結果を一時ファイルのエクスポート JSON として `~/workspace/token-consumption-design-20261212/tools/operate_metrics.py daily --hooks <フック側JSON> --chats <チャット側JSON> --date <対象日>` へ渡す。対象日は本単位の対象日（前日 JST）と同じ。出力のうち status=candidate の系統と、冷間開始の status=note の系統（順位と全体に占める割合つき）と、環境全体の判定を、本単位の報告へ併記する。その場では判断しない（分類は unit-39 観点8 (g) の週次が担う）。エクスポート JSON は実行ごとの一時ファイルとし、保持しない。

併記には限界を添える：検知は最短でも翌日であり、見逃し量の上限は暴走した系統の1日分の消費である（実測最大は約6.9億トークン、2026-12-25 の notify-relay-infra-watch）。曜日変動の大きさは未確定であり、候補には誤候補が混ざる前提である。

失敗の扱い：本段が失敗した場合は、本単位の既存の失敗の扱いに沿って、本段の失敗として分けて報告する（失敗した工程と理由をそのまま報告する）。本来の記録の成否とは分けて扱う。
