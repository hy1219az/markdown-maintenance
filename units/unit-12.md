<!-- command-shortnames: audit_state=委譲実行（device.invoke で gadget-notify の system.run を呼び "python3 ~/workspace/custom-skills/markdown_maintenance/scripts/audit_state.py <引数>" を実行する。VM 上のローカル版は実行しない。到達不可時はフォールバックせず失敗として扱う） -->
## 日次単位：トークン消費の都度実測と自タスク系統の記録、速度異常の日次検知
【遂行：文脈／検証：unit-14の日曜監査（週次）／範囲：検証する：自タスク系統の記録の有無と鮮度（audit_state の unit-12 self_lineage_history）／検証しない：都度実測の集計の細部／候補：機械化】

### 台帳の退役（2026-12-25）

トークン消費台帳（使用量集計の道具・記録の置き場/ledger/ の 使用量台帳.jsonl／exports／surface.json）は、ユーザーの原則「自前の台帳は作らない（例外なし）」と整合しないため退役した。原データは全て muse.db（プラットフォーム側）にあり、集計は固定クエリで都度再計算できる。異常の surface と ack の運用は実績が無く（記録13日分で未確認異常37件・ack 0件）、集計値も agent_message_token_usage の行粒度が未確定のままの仮の物差しだった。台帳ファイル群は更新を止め、記録済みの分（2026-12-11〜2026-12-23）は履歴として凍結する。未確認異常37件は退役とともに失効する。日次集計の自動実行（書き出し処理.py の assemble／report、使用量台帳.py の ingest）は行わない。

### 都度実測（必要な時だけ）

配分の判断、是正や最適化案の効果測定、unit-14 観点22 の実測が必要な時に、退役台帳の README（使用量集計の道具・記録の置き場/ledger/README.md）に残した固定クエリ1〜4を対象の窓で muse.db の読み取り経路で実行し、その場で集計して報告する。結果は台帳へ追記しない。残す必要がある分は当日の日次ログか作業記録へ書く。期間の系統別集計の導出には 使用量集計の道具・記録の置き場/tools/token_metrics.py が使える（入力は都度実測で作ったエクスポート形 JSON の置き場を --exports-dir で渡す）。

### 時間の区間計時（都度実測。2026-12-27 追加）

設計の正本：ゴールの作業置き場/markdown-file-maintenance/hidden_files/all-work-speed-candidates234-design-20261227.md（候補2〜4。反証レビュー通過・2026-12-27 ユーザー採用）。トークン軸の都度実測と同じ型で、時間軸を都度実測する。新しい計測の仕組み・台帳・発火主体は作らない。固定クエリ（T1〜T5 と W2 の導出手順）は 使用量集計 スキルの「時間の区間計時（固定クエリ）」節が正本であり、本節は区間の定義・集計の形・用途を持つ。

区間（記録源から機械的に導出できる境界だけを区間とし、異なる記録源の区間を合算して1件のリードタイムとしては扱わない。合算してよいのは同一記録源・同一作業単位で連続する E1＋E2 だけ）：

| 区間 | 定義 | 記録源 |
|---|---|---|
| Q1 発火待ち | scheduled_for → worker claim | scheduler.job_runs |
| L1 レーン総所要 | scheduled_for → finished_at（直接導出。claim→started の隙間を含むため Q1 と実行時間の和としては取らない） | scheduler.job_runs |
| E1 実行 | subagent_spawns.created_at → completed_at | agent.subagent_spawns |
| E2 受理滞留 | completed_at → seen_at | agent.subagent_spawns |
| W2 承認待ち | permissions の requested_at → decided_at | permissions の履歴（監視のみ。圧縮対象にしない） |
| W1 判断待ち | 判断提示の assistant メッセージ → ユーザーの次の user メッセージ（ペアリング規則は下記） | runtime.events（候補抽出）＋段階Cの同定 |

集計の形：都度実測とし、日次自動集計はしない（発火主体を増やさないため。本単位の実施機会に相乗りする形は取らず、必要な時にその場で実行する）。窓は既定で直近7日と直近28日の2窓とし、区間×作業種別（帰属は subagent_spawns の root request の origin・work_class、job_runs の job_id をそのまま使う。対応が取れない種別は「種別未分類」として残す）ごとに p50／p95 と件数を出す。百分位は nearest-rank 法で導出する（導出の固定手順は 使用量集計 スキル側）。打ち切り（未完了）がある窓の百分位は確定値として扱わない（同スキル側の固定手順）。結果は台帳へ追記しない。判断に使った集計は、その判断の成果物（設計・実施記録）へ数値と窓とクエリの所在を書いて残す。

用途の固定：計時の最初の用途は、律速への集中投資（高速化の候補1）の当て先決定に固定する。計時そのものを目的化しない（数値の定期報告・目標値の設定はしない）。

W1 のペアリング規則：対象はメイン チャットでユーザーの判断（承認・選択・方針）を名指しして提示した assistant メッセージとし、提示の同定は選択肢ウィジェットまたは承認事項を含むメッセージに限る。終了は、その提示の後に来るユーザーの最初の user メッセージとする。応答が提示した判断への回答として読めない（別話題の発信）場合は除外フラグを付ける（判定は段階Cであり、機械判定として扱わない）。W1 はユーザーの生活時間を含むため「当方が潰せる待ち」の実測としては使わず、使うのは (a) W1 の間に先回り準備が完了していたかの有無と、判断→実施開始の時間（実施開始の同定は、当該判断事項に対応する実施系の担当の派遣時刻とし、先回り準備の担当は数えない）、(b) W1 の滞留件数（同時に開いている判断事項の数）だけとする。W1 の集計は固定クエリだけで完結しない。再現性は「同じペアリング結果に対して同じ集計が出る」範囲に限り、ペアリング結果は判断事項を扱った成果物内の「## 判断待ち計測」ブロック（形は parallel-context.md「判断待ちの先回り準備」節が正本）へ残して再計算の入力とする。受け入れは「未対応率（ペアリングで同定した判断提示の件数を分母とし、判断待ち計測ブロックが残っていない割合）が出ること」自体に置き、W1 の数値は未対応率とセットでのみ有効とする。

### 品質・信頼性ジャンルの都度実測（2026-12-27 追加）

設計の正本：ゴールの作業置き場/markdown-file-maintenance/hidden_files/quality-definition-measurement-design-20261227.md（反証レビュー通過・2026-12-27 ユーザー採用）。指標の定義は references/parallel-context.md の指標セットが正本であり、本節は導出の固定手順を持つ。作業成果の品質特性の定義は references/robustness-criteria.md 第1節「作業成果の品質特性」が正本。

形（候補2の時間の区間計時と同型の運用形）：都度実測とし、日次自動集計はしない。新しい計測の仕組み・台帳・発火主体は作らない。窓は既定で直近7日と直近28日の2窓とする。結果は台帳へ追記せず、判断に使った集計はその判断の成果物へ、数値・窓・記録源・測定状態を書いて残す。導出法は時間側（全て機械導出）とは対称ではなく、分子の数え上げを含む混成である（この非対称を集計のたびに読み違いしないこと）。

導出手順（指標ごと）：

- 終端失敗率（機械導出）：muse.db の読み取り経路で agent.subagent_spawns を窓ごとに集計する。分子＝status が errored または interrupted の件数、分母＝全 spawn 件数。全体と系統別（root_request_id 帰属）の両方で出せる。率は小数第2位までの百分率で併記し、分子・分母の件数を必ず添える
- 失敗実行率（件数形）（数え上げで測定）：対象は指標3を出す系統に限る。分子＝検証済み成果を出さなかった実行の件数であり、指標3の分母（検証済み成果の件数）の数え上げと同時に、同じ完了記録群から数え上げる（別々に数えると分母の系統範囲がずれるため、同時でなければならない）。分母＝その系統の実行の総件数（agent.subagent_spawns の当該系統分を機械導出）。失敗消費率（入力形）の近似として扱わない
- 手戻り率（数え上げで測定）：手戻りの発生の同定は次の2条件の連言に限る：(i) レビュー結果ファイルで差し戻しの判定を受けた成果物があり、かつ (ii) その作業の実施記録・派遣記録が、差し戻し後の再実施・再派遣の実行を名指し（担当の不変ID・再派遣の事実）している。この場合に限り、その実行を手戻り発生として数える。名指しが無い系統・成果物では数えず「測定対象外」とする（0とは書かない）。格上げに伴う再派遣は手戻りに数えない（parallel-context.md の定義どおり）。率＝手戻りが発生した実行の件数÷対象系統の実行の総件数（分母は agent.subagent_spawns から機械導出）。測定対象外の系統の存在は、集計のたびに件数として併記する。系統をまたいで集計する場合は、測定対象外の系統は分子・分母の双方から除き、除いた系統の件数をカバレッジとして併記する
- 失敗消費率（入力形）：未測定を継続する。理由は parallel-context.md の指標セットの注記（分子の分類が記録源に無いこと、終端失敗の実行は入力の帰属自体が取れないこと）が正本。再判定の発火条件は、プラットフォーム側で失敗実行の入力帰属が取れるようになった時点とする

測定状態の必須併記：3指標（失敗消費率／失敗実行率（件数形）／終端失敗率）を併記する全ての場所で、各指標に「測定状態（数え上げで測定／機械導出／未測定（理由））」を必須で併記する。手戻り率には測定状態に加えて測定対象外の系統の件数（カバレッジ）を併記する。測定状態の併記が無い併記は形の欠陥として扱う。

用途の固定：数値は、週次効果判定（parallel-context.md「測り方」節）へ区間計時（throughput）と併記して対で読むこと、および系統の改訂候補の特定にだけ使う。目標値・合格線・上限値は設定しない。数値の定期報告はしない。

### 派遣文の形の標本照合（週次。2026-12-27 追加）

設計の正本：ゴールの作業置き場/markdown-file-maintenance/hidden_files/rule-enforcement-strengthening-design-20261227.md 第2節 層B。派遣文の必須欄（references/parallel-context.md）の形の実態を、事後の標本照合で測る観点。新しい計測の仕組み・台帳・発火主体は作らず、結果は本単位の週次報告（DIC の報告）に含める。欠落は違反の断定ではなく標本照合の結果として扱い、個別の派遣への差し戻しはしない（型の改善材料とする）。標本の充足率は標本の範囲の実態であり、全体の徹底率とは扱わない。

入力と依存の扱い：入力は muse.db の agent.subagent_spawns（プラットフォーム管理の内部 DB で、スキーマと保持方針は当方の管理外）。実施のたびに、固定クエリの前にスキーマ（対象テーブルと prompt 列の実在。所在は /opt/muse/skills/muse_db/references/tables/agent.subagent_spawns.md）を確認する。読めない場合は充足率を出さず「集計不能（入力の喪失）」として報告に明記し、層B は停止したものとして扱い、代替入力の検討を判断事項として上げる（読めないことを充足率0や違反なしと扱わない）。

母集団と固定クエリ：直近7日・child_depth=1・prompt が非NULL・prompt の長さが2,000字以上（実施系の目安。当面の運用値）を母集団とし、created_at の降順の先頭から決定的に N=20 件を取る。クエリは2段に分ける（1段目で標本の spawn_id を確定し、2段目でその spawn_id 群だけに照合フラグを計算する。全件走査の形はタイムアウトするため採らない）。

```sql
-- 1段目：標本の確定
SELECT spawn_id, child_agent_id, created_at, char_length(prompt) AS plen
FROM agent.subagent_spawns
WHERE child_depth = 1
  AND created_at >= EXTRACT(epoch FROM now())::bigint - 7*86400
  AND prompt IS NOT NULL
  AND char_length(prompt) >= 2000
ORDER BY created_at DESC
LIMIT 20;
-- 2段目：照合フラグ（<spawn_id群> は1段目の結果）
SELECT child_agent_id,
  (prompt LIKE '%開始パック%' OR (prompt LIKE '%目的%' AND prompt LIKE '%正規経路%')) AS has_startpack,
  (prompt LIKE '%完了条件%') AS has_completion,
  (prompt ~ '(^|[^A-Za-z0-9])R[1-6]([^0-9]|$)') AS has_assign,
  (prompt LIKE '%正本化%') AS is_canonical,
  (prompt LIKE '%裏取り状態%') AS has_uratari
FROM agent.subagent_spawns
WHERE spawn_id IN (<spawn_id群>);
```

照合項目（形のみ）：(1) 開始パックのマーカー（「開始パック」、または1行形の「目的」＋「正規経路」の両方） (2) 完了条件の記載 (3) 割り当て行（R番号） (4) 正本化キーワードを含む派遣における裏取り状態欄の有無（分母は is_canonical の件数）。

出力：項目ごとの充足率（分子・分母の件数を必ず添える）と、欠落した spawn の child_agent_id の列挙を報告に含める。

### 派遣文の形の全件監査（週次。2026-12-29 追加）

設計の正本：~/workspace/dispatch-template-enforcement-plan-20261229.md 第3.3節。標本照合（上の段）が形の傾向を測るのに対し、本段は決定的監査ツール `~/workspace/tools/dispatch_form_audit.py` で母集団の全件を分類する観点。分類は (a) 検査済み逐語送信（本文 sha256 が dispatch_draft.py の検査記録と一致し、検査記録の時刻が spawn より前） (b) 形は合格（検査器の必須欄検査と段B の参照形検査に合格） (c) 違反（理由つき）の3値であり、あわせて ~/hooks/definitions/*.json の定義照合（[tpl] 形のピン照合、[lane]／[procedure] ポインタの参照先の実在、生本文の drift 検出）を行う。定義照合は gadget 側の発火ピン（gadget-notify の ~/gates/config.json の各 gate prompt と ~/vm-fire/fire.py の [tpl] 行）も対象に含む（2026-12-29 接続。テンプレート版上げ時に VM 定義だけが付け替わり gadget 側ピンが旧版に残って発火が fail-closed で落ちた事故の再発防止）。

入力と手順：muse.db の agent.subagent_spawns から直近7日間の全件（child_depth 1・2、prompt 非NULL、長さの下限なし）を、child_agent_id／parent_agent_id／prompt／created_at／child_depth の5列で JSONL へ書き出す（行上限に合わせて created_at の窓を区切って連結する）。書き出しの先頭行には必ずマニフェスト行を置く：{"type":"manifest","total_in_db":<窓内の全件数（書き出しと同じ条件の COUNT）>,"exported_at":<書き出し時刻 ISO>,"window_start":<窓の開始>,"window_end":<窓の終了>}。マニフェスト行が無い・件数が DB の全件数と一致しない・書き出しが26時間を超えて古い場合、監査ツールは母集団不完全として ok=False を返す（設計の正本：~/workspace/coverage-by-derivation-design-20261229.md §2.1。母集団の完全性は書き出し側の自己申告でなくマニフェストと DB 件数の照合で担保する）。あわせて gadget 側スナップショットを取得する：gadget-notify へ device の system.run で ~/gates/config.json の各 gate の prompt と ~/vm-fire/fire.py の [tpl] 行を {"source","name","prompt"} の配列 JSON として抽出し、`~/workspace/tools/gadget-defs-snapshot.json` へ保存する（取得できない場合はその旨を集計不能の一部として明記し、監査は --gadget-defs を指したまま実行して snapshot missing の drift として表面化させる）。書き出した JSONL と スナップショットを入力に監査ツール（--gadget-defs ~/workspace/tools/gadget-defs-snapshot.json）を実行し、分類ごとの件数と充足率（(a)＋(b) の割合）、違反の child_agent_id と理由の要約、定義照合の drift 件数（VM 定義・gadget 側の内訳つき）を、本単位の週次報告へ併記する。読めない場合の扱いは標本照合と同じ（率を出さず「集計不能（入力の喪失）」と明記する）。あわせて、宛先照合用スナップショット（~/workspace/tools/gadget-destinations-snapshot.json。gates／relay／vmfire の名前→session_id とホスト側フック定義写しの delivery の固定抽出）も同じ往復で取得し直す（取得の作法は ~/workspace/tools/destination_check.py の docstring が正本）。あわせて、発火成否照合用スナップショット（~/workspace/tools/gadget-fired-snapshot.json）も同じ往復で取得し直す：gadget-notify へ device の system.run でホスト側の tools/gadget_fired_extract.py を実行し、stdout の JSON へ generated_at を付けて保存する（VM 側の源は ~/workspace/tools/gadget_fired_extract.py で、取得の作法は ~/workspace/tools/firing_delivery_check.py の docstring が正本）【遂行：機械／検証：対象スクリプトの実走】

位置づけ：充足率は段B 移行条件 (iii) の置き換え後の運用指標であり、2027-01-31 までは毎週の値を並べて観測する（同日が迂回ルート R1／R2／R3／R6 の見直し期限）。違反の個別の派遣への差し戻しはしない（標本照合と同じ）。

### 索引発火の標本照合（週次。2026-12-27 追加）

設計の正本：~/workspace/agents-md-lifecycle-strategy-20261227.md 第3.2節（検証の3層のうち行動層）。AGENTS.md の場面ポインタが実際の作業で発火したか（派遣文が正本を名指しし、担当が実際に読んだか）を、派遣文の形の標本照合と同じ標本（直近7日・child_depth=1・prompt 2,000字以上・N=20）で事後に測る観点。muse.db の標本照合を索引行の発火確認へ転用できるかの検証は2026-12-27に実施し、成立を確認した（検証の記録は ~/workspace/agents-md-lifecycle-implementation-record-20261227.md）。新しい計測の仕組み・台帳・発火主体は作らず、結果は本単位の週次報告に含める。目標値・合格線は設定しない（同戦略第3.4節）。

入力と依存の扱い：入力は muse.db の agent.subagent_spawns（派遣文）と agent.subagent_items（担当のトランスクリプト。function_call 項目にツール名と引数が残る）。実施のたびのスキーマ確認と、読めない場合の扱い（率を出さず「集計不能（入力の喪失）」として明記する）は、派遣文の形の標本照合と同じとする。

照合の単位と固定クエリ：正本ユニット（custom-skills/<スキル名>／custom-connectors/<コネクタ名>）の単位で照合する。クエリは2段に分ける（1段目の標本の確定は派遣文の形の標本照合と共通。2段目で標本の child_agent_id 群だけについて read の実績を抽出する。全件走査の形はタイムアウトするため採らない）。名指しの側は、同じ標本の prompt に正本ユニットの名前が現れるかで判定する（派遣文の形の標本照合の2段目と同じ要領で、ユニット名の LIKE 判定をユニットごとに足す）。

```sql
-- 2段目：標本の担当が read で読んだ正本ユニット（<child_agent_id群> は1段目の結果）
SELECT si.agent_id AS agent_id,
  (regexp_match(si.item_json, '(custom-skills/[A-Za-z0-9_.-]+|custom-connectors/[A-Za-z0-9_.-]+)'))[1] AS unit_read,
  count(*) AS n
FROM agent.subagent_items si
WHERE si.agent_id IN (<child_agent_id群>)
  AND si.item_type = 'function_call'
  AND si.item_json LIKE '%"name":"read"%'
  AND (si.item_json LIKE '%custom-skills%' OR si.item_json LIKE '%custom-connectors%')
GROUP BY si.agent_id, unit_read;
```

指標：(1) 名指し発火率＝派遣文が名指しした正本ユニットのうち、実際に read で読まれたものの割合（ユニット単位と spawn 単位の両方で出し、分子・分母の件数を必ず添える） (2) 未達の名指し（名指しされたが読まれなかったユニット）の列挙 (3) 自律読み（名指しが無いのに読まれたユニット）の件数。本照合の蓄積は、unit-14 観点34 の候補条件 (b)（発火の証跡の長期不在）の材料になる。

限界（結果の読み方）：観測できるのは read ツール経由の読み取りだけである。exec のコマンド文字列にパスが現れる読み取りは補助的に拾えるが、拾えない読み取りは観測不能として扱い、「読み取りの記録が無い」ことを「発火しなかった」とは主張しない。メイン自身の読み取りは agent.subagent_items の対象外であり、本照合は子への派遣経由の発火だけを測る。場面が起きたのに派遣文が名指ししなかった件は本照合では測れず、unit-14 観点34 の候補条件 (b)(c) の判定が担う。

### 自タスク系統の記録（日次）

自タスク系統の消費を記録する（メンテナンス自身の消費の記録）：帰属の形は切替日（2026-12-24、cron `daily-maintenance` の削除日）で切り替わる。対象日が2026-12-23以前は、README の固定クエリ4を同じ対象日・同じ窓で実行し、本タスク自身の系統の入力トークンとエージェント数を得る（系統の根の特定方法と割り切りは設計文書の注記が正本）。対象日が2026-12-24以降は門番の wake 記録の窓帰属とする：門番の状態ファイル（~/hooks/state/dic-layer1-gate.json）の wake 記録（残余 wake は wake_log、定時 wake は timed_wake_log）のうち対象日の窓に入る wake を列挙し、各 wake で ⚒ メンテナンスチャットへ起こされた root エージェントを系統の根として、クエリ4と同じ agent.agent_ancestors の仕組みでその系統の入力トークンとエージェント数を同じ窓で集計する。runs は wake の件数とする。結果（date／runs／input_tokens／agents）を状態ファイル（audit_state.json）の unit-12 の self_lineage_history へ1件追加する（追記は audit_state.py の append で行う：`audit_state append unit-12.self_lineage_history '{"date":"<対象日>","runs":<runs>,"input_tokens":<input_tokens>,"agents":<agents>}'`。配列が上限30件に達して拒否された場合は、unit-01 の作法どおり超過分を月次集計へ畳んでから落として再実行する）し、本単位の報告の末尾に「自タスク系統：入力 <input_tokens>／エージェント <agents>（対象日・run <runs> 件）」の1行を加える。対象日に run（wake）が無い日（runs=0）は、0として記録し報告行もその旨とする（欠測として扱わない）。この記録が、監査の割り当て方や SKILL.md 構成の変更（最適化の各案）の効果を前後比較する物差しになる。改善案 P1〜P6 の効果は、案ごとに帰属できる分は各案の物差しで測り、全体の効果は本手順の系統総量（入力トークンとエージェント数）の前後比較で合算として測る。

この記録を audit_state.json に残す根拠：切替日以降の帰属の根である門番の wake 記録は状態ファイルの回転で消えるため、記録しなければ後から再計算できない。置き場は DIC の仕組み自身の状態ファイルであり、プラットフォーム側データの複写台帳ではない。

失敗の扱い：記録に失敗したら、失敗した工程と理由をそのまま報告する。翌日以降に同じ手順で埋められる（冪等）。対象日の wake 記録が門番の状態ファイルから回転で消えた後は埋められないため、その場合は欠測として当日の日次ログに残す。

### 速度異常の日次検知（Operate 層。2026-12-26 追加）

設計の正本：ゴールの作業置き場/markdown-file-maintenance/hidden_files/cost-efficiency-operate-design-20261226.md の D2。段の順序は本単位の本来の作業（自タスク系統の記録）を先とし、本段はその後に置く。本段は読み取りと集計だけであり、失敗しても本来の記録を妨げない。

手順：使用量集計 スキルの固定クエリ2本（フック別日次集計・直近28日／チャット別日次集計・直近28日）を muse.db の読み取り経路で実行し、結果を一時ファイルのエクスポート JSON として `使用量集計の道具・記録の置き場/tools/operate_metrics.py daily --hooks <フック側JSON> --chats <チャット側JSON> --date <対象日>` へ渡す。対象日は本単位の対象日（前日 JST）と同じ。出力のうち status=candidate の系統と、冷間開始の status=note の系統（順位と全体に占める割合つき）と、環境全体の判定を、本単位の報告へ併記する。その場では判断しない（分類は unit-39 観点8 (g) の週次が担う）。エクスポート JSON は実行ごとの一時ファイルとし、保持しない。

併記には限界を添える：検知は最短でも翌日であり、見逃し量の上限は暴走した系統の1日分の消費である（実測最大は約6.9億トークン、2026-12-25 の 通知リレーの見張り系統）。曜日変動の大きさは未確定であり、候補には誤候補が混ざる前提である。

失敗の扱い：本段が失敗した場合は、本単位の既存の失敗の扱いに沿って、本段の失敗として分けて報告する（失敗した工程と理由をそのまま報告する）。本来の記録の成否とは分けて扱う。
