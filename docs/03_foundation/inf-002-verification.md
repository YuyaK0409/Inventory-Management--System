# INF-002 リポジトリ構成・開発ルールの検証記録

- Version: 0.1
- Status: Approved（2027-01-01 JST・STEP 5全5件A、修正後再検証合格）
- Date: 2027-01-01 JST
- 管理: Issue #90 / PR #107 / WBS 3.2
- 参照: [開発ルール](development-rules.md)、[基盤構築計画](foundation-plan.md)、[STEP 4レビュー記録](https://github.com/YuyaK0409/Inventory-Management--System/pull/107#issuecomment-8256526146)

## 対象・意思決定

base: 503c9303d1100958c355c793a7ab5eb7882200a5、STEP 4対象HEAD: 3a1980cbab78982e9b30cc044c59deec864b2ae8。STEP 5責任者全5件A：秘密除外強化、F02移行終了条件、PRテンプレート、文書整合・検証記録、再検証合格後の正式承認。

## 指摘と修正

| ID | 指摘 | 修正 |
|---|---|---|
| R01 | 追加秘密/バックアップ10パスがstageable | .envrc/.env~、Git認証、SSH秘密鍵名、鍵・パスワードDB拡張子、PostgreSQL認証、圧縮SQLバックアップを除外 |
| R02 | CI導入のみと読めるF02終了条件 | 基盤計画F02準拠、INF-014〜016実証＋責任者の明示終了、再適用禁止 |
| R03 | PR証跡の専用欄不足 | SHA・環境・日時・検証・証跡・F02根拠・レビュー・承認を明示 |
| R04 | Draft参照と適用の曖昧さ | README・AGENTS・開発ルール・検証記録を整合 |

## STEP 4の履歴（2026-12-31 JST）

初期26除外・17追跡、既存68非除外、Git改行/バイナリ3/3、命名5/5、既存対象外66同SHA。追加10パスはFail。修正案のみ隔離環境で41除外・20追跡・既存68非除外、実ステージPass。STEP 4ではPR未反映、正式承認保留だった。

## STEP 5再検証

2027-01-01 JST、隔離Linux Git 2.56.1、GitHub取得ファイルを用いた架空パスの検証。実秘密を生成しない。修正コミット `a1ff25a757c9961ba2ab07228620cdfce45e6a34` の全18ファイルをGitHubから取り直して同一内容で再検証した。最終承認HEADはPRコメントで照合する。

| ID | コマンド・期待結果 | 実結果 |
|---|---|---|
| V01 | git diff --cached --check、git ls-files：18ファイル・空白エラーなし | Pass |
| V02 | git check-ignore --no-index：除外41・追跡20・既存68非除外 | Pass 41/41・20/20・68/68 |
| V03 | 架空ファイルで git add --all / git ls-files：除外と追跡を実証 | Pass 41/41・20/20 |
| V04 | git add / git show :path / git checkout-index --prefix：LF・CRLF・PNG保持 | Pass 3/3 |
| V05 | git check-ref-format --branch：命名例 | Pass 5/5 |
| V06 | UTF-8/LF・末尾改行、空.gitkeep、コメントのみ.env.example、相対リンク | Pass（25リンク、空ファイルは例外） |
| V07 | F02・PRテンプレート欄・Draft参照と承認済み方針の照合 | Pass |
| V08 | GitHub取得内容・対象外blob SHA、main、CI runの照合 | Pass：18/18取得内容一致、既存対象外66/66同blob SHA、main不変。CI PR/push run 0/0（Not Run） |

STEP 4では追跡済み.envが.gitignoreで保護されない制約を架空ファイルで実証済み。今回も.gitignoreを正式スキャンの代替にしない。

## 残存事項

| 項目 | 状態・理由 | 引継ぎ |
|---|---|---|
| Cursor/WindowsのEditorConfig実機動作 | Not Run（実エディター環境なし）。Git改行実測とは区別 | INF-003/004で初期構築時確認、INF-008/009でLint・型ゲート |
| 製品依存/lock・起動・DB/Compose/通信 | Not Run（未構築） | INF-003〜007 |
| 証跡の正式管理 | 未構築 | INF-013 |
| CI・Gitleaks・依存/イメージスキャン・Ruleset | Not Run（未構築） | INF-014〜016 |

F02限定移行運用。未実施をPassにしない。AWS・契約変更・CD・mainマージ・Issue Closeは対象外。既承認のWBS・RTM・設計・ADR-010は変更しない。正式承認は以下のとおり。

## 正式承認（2027-01-01 JST）

責任者のSTEP 5全5件Aに従い、R01〜R04修正済み・適用可能な検証合格を確認したため、INF-002成果物差分全18ファイル（設定、配置先、README/AGENTS追記、開発ルール0.2、検証記録0.1）を正式承認する。対象は修正コミット `a1ff25a757c9961ba2ab07228620cdfce45e6a34` と、この承認記録の追記差分。最終HEAD照合はPR #107の最終検証コメントを正とする。既承認の計画・ADR-010 Accepted・RTM・WBS・要件設計は変更しない。実エディター・CI・製品検証・正式セキュリティスキャンは承認された後続工程への引継ぎでありPassではない。Issue #90はOpen、見積1.7h維持、実績・終了日は別途確認、mainマージ・Issue Close・AWS操作・契約変更・保護設定変更・後続着手は未実施。
