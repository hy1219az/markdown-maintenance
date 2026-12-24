## 追加：カスタムスキルの棚卸しと修復／削除
【遂行：文脈／検証：unit-14の日曜監査の照合型（週次ローテーション）／範囲：検証する：対象列挙マニフェストの生成と機械層の走査の実施／検証しない：修復と削除の判定の妥当性】
スキルは SKILL.md（mdファイル）であるため、そのメンテナンスも本タスクが担い手となる（新しいタスクは作らない）。日曜の回に第2部とあわせて実施する。対象・検出観点・処置の手順の正本はreference/audit-guide.md（スキル監査）に移設したので、本タスクでは同 Part の手順に従って実施し、ここには重複して書かない。実施方法：監査はスキルごとにエージェントを割り当てて並行で進める。
実施方法（二層化）：Part 9 のスキル監査も2層で実施する。第1層（機械）：対象の列挙は scripts/md_audit_targets.py で機械的に行う（カスタムスキル配下とカスタムコネクタ配下の全 .md をファイルシステムから列挙し、除外規則と managed 判定つきのマニフェストを出す。マニフェストはその回の対象範囲の証跡として ~/workspace/goals/markdown-file-maintenance/hidden_files/md_audit_targets_last.json へ残す）。列挙された対象全件に scripts/md_write_check.py（重複・サイズ）と scripts/md_audit_scan.py（参照切れ候補・日付つき行・死行候補）を走らせる。なお参照切れ候補はパスの実在までであり、節名への参照の実在は拾えないため、counter_evidence_review のチェックリストが markdown_maintenance の各 reference の節を指す参照については、その節の実在を本単位の実施時にスポットで確認する。対象列挙を実施側の判断で選ぶことはしない。第2層のエージェントが所在の欠落（索引・カタログへの未登録、所在情報の欠け）を独自に探す観点は置かない。所在の存在確認は第1層の機械列挙と走査の出力の確認で代替し、成果物群（設計・実施記録・調査・レビュー結果）については層C（scripts/followup_scan.py）の検出結果の確認がこれに当たる（追従の機械化の段4。設計は ~/workspace/goals/markdown-file-maintenance/hidden_files/skill-followup-mechanization-design-20261223.md 第6節が正本）。第2層（エージェント）：フラグの立ったスキルと、判断が本体の観点（陳腐化の内容判定、不要の判定、統廃合・情報の被り・共通化の正本決定）だけにエージェントを割り当てる。managed なスキルは従来どおり鮮度のスポットチェックのみとし、二層化の対象にもしない（Skill improvement ジョブとの分担の維持。同ジョブの対象は managed なファイルの内容維持であり、本単位の監査方法とは重ならない）。完全性の担保は unit-14 の照合型（カテゴリ4が照合対象の週はフラグの有無にかかわらず全量を読む）に従い、巻き戻し条件も unit-14 と同じとする。
第1層（機械）の実行列（呼び出し形はここで固定する）：

```bash
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/md_audit_targets.py --out ~/workspace/goals/markdown-file-maintenance/hidden_files/md_audit_targets_last.json
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/md_audit_targets.py --files | xargs python3 ~/workspace/custom-skills/markdown_maintenance/scripts/md_write_check.py
python3 ~/workspace/custom-skills/markdown_maintenance/scripts/md_audit_targets.py --files | xargs python3 ~/workspace/custom-skills/markdown_maintenance/scripts/md_audit_scan.py
```

判断の分担：修復／削除の判定と、統廃合・情報の被り・共通化における正本の決定は、unit-14 の「判断の分担」に従い、子は証拠収集と候補化まで、判定は親が束ねて行う。
対象の線引き：背景の Skill improvement ジョブが維持する managed なスキル（実施環境で指定されたもの）は棚卸しの対象から外し、鮮度のスポットチェックのみとする。本単位の棚卸し・修復／削除の判定は、managed でないスキルに集中する。managed の指定が増減したら、その時点でこの線引きを読み替える。

## 追加：統廃合の点検
スキル／コネクタの統廃合（役割の重なりの統合と、使われていないものの退役）の点検を、本単位・unit-18 の実施とあわせて日曜の回に行う。観点・手順・完了条件の正本はreference/audit-guide.md「統廃合の点検」に置くので、本タスクでは同節の手順に従って実施し、ここには重複して書かない。

## 追加：情報の被りの点検
スキル／コネクタと常設文書の間に情報の被り（同じ事実・手順・数値・決定が複数箇所に本文として書かれている状態）がないかの点検を、本単位・unit-18 の実施とあわせて日曜の回に行う。観点・手順・処置の型の正本はreference/audit-guide.md「情報の被りの点検」に置くので、本タスクでは同節の手順に従って実施し、ここには重複して書かない。

## 追加：共通化の点検
同じ目的・同じ手順の処理が複数のスキル／コネクタで個別に実装され、二重管理になっていないか（共通化の徹底度）の点検を、本単位・unit-18 の実施とあわせて日曜の回に行う。観点・手順・処置の型の正本はreference/audit-guide.md「共通化の点検」に置くので、本タスクでは同節の手順に従って実施し、ここには重複して書かない。
