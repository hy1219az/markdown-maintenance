# unit-33 参照資料（恒常化の経緯とプラットフォーム自動生成との対応）
【遂行：文脈／検証：なし】

（markdown_maintenance の参照ファイル。2026-12-20の再構成で実施経路から分離した。指定された条件のときだけ読む）

恒常化の経緯：当初は効果証拠③（生成側の劣化なし）の観測を待ってから組み込む案Bが担当推奨だったが、ユーザーが案A（今すぐ統合する）を選択した（2026-12-20）。③の照合は統合の条件ではなく、本単位の初回実施時の確認項目として残す（後述）。

### プラットフォーム自動生成との対応（圧縮基準の前提）

正本：~/docs/self_improvement.md、~/docs/feed.md、~/docs/goals.md、~/docs/memory.md。

| 生成ジョブ | 入力 | 維持・生成先 | 使う信号 |
|---|---|---|---|
| Memory（日次〜） | 会話、メール、チャット、電話通知、銀行記録、SNS | ~/MEMORY.md、~/USER.md、~/memory/topics/ | 永続的な事実・好み・決定と、その出典 |
| Relationships（日次） | 同上 | ~/memory/people/、~/memory/groups/ | 人物・グループの事実、関係の経緯と性質、近さの順位 |
| Goals（日次〜） | ユーザーの活動 | Goals タブのトラッキング項目とゴールの状態 | 進捗と状態。briefing は新規生成されない（~/docs/goals.md） |
| Shopping（日次〜） | 購買の文脈 | ~/memory/shopping/PROFILE.md | 持続する購買の好み |
| Travel（日次〜） | 旅行の文脈 | 現行対象外：~/memory/travel/ は存在せず、対象ファイルも実行の形跡も無い（references/unit-31-record.md の記録が正本） | 対象が現れた時点で扱いを決める |
| Alignment（日次） | 過去の対話 | ~/dreams/alignment/derived/ALIGNMENT_SYNTHESIS.md | ユーザーの訂正・決定・評価の機微。生成物は直接編集しない |
| Skill improvement（日次） | — | skill.yaml／connector.yaml に skill_improvement.managed: true のあるカスタムスキル／コネクタ文書 | 主たる書き手は同ジョブ。こちらの圧縮対象からは除外する |
| Feed 生成（システム管理の周期） | brief、プロフィール・メモリ、アクティブなゴール、過去の投稿、taste summary（トランスクリプト自体は読まない） | Feed の投稿 | 好み・ゴール・既出回避。メモリの事実と好みが入力信号になる |

- 常設ファイル（AGENTS.md 等）は生成を介さず毎回の文脈へ直接注入される一次入力であり、表記圧縮の効果とリスクが最も直接に効く。
