# リポジトリ構成・開発ルール

- Version: 0.2
- Status: Approved（2027-01-01 JST・STEP 5全5件A、修正後再検証合格）
- Date: 2027-01-01 JST
- 管理: Issue #90 / INF-002 / WBS 3.2
- 参照: [基盤構築計画](foundation-plan.md)、[ADR-010](../adr/ADR-010-development-quality-foundation.md)、[計画書](../00_project/project-plan.md)、[AGENTS.md](../../AGENTS.md)、[INF-002検証記録](inf-002-verification.md)

## 1. 構成と責務

単一Gitリポジトリにbackend/app・backend/tests・backend/migrations、frontend/src・frontend/tests、generated、docs、.github/workflowsを配置する。空ディレクトリは .gitkeep で追跡し、実ファイルが入れば後続Issueで不要なプレースホルダを除去する。既存文書は移動しない。docs/02_basic_design/openapi.yaml は設計契約の正本であり、生成物は別管理する。

| 対象 | 所管・完成条件 |
|---|---|
| backend/ | INF-003（FastAPI・正式uv.lock）、INF-005（DB/Alembic）、INF-008/010（検査） |
| frontend/ | INF-004（Next.js・正式package-lock.json）、INF-009/012（検査） |
| compose.yaml / Dockerfile | INF-006、イメージ品質 INF-015 |
| .env.example | INF-002はコメントのみ予約、項目・秘密管理・通信の検証はINF-007 |
| generated/ | INF-011（契約・型生成・差分判定） |
| .github/workflows/ | INF-014（CI）、INF-015（スキャン）、INF-016（品質ゲート実証・保護設定） |
| 証跡 | INF-013（採番・配置・保存）。機密を含む生ログ等は公開しない |

## 2. Git・PR

GitHub Flow、短命なIssue単位ブランチを使用。mainから分岐し、例: feature/91-inf-003-fastapi、fix/90-description、docs/90-description、chore/90-inf-002-repository、ci/102-description。命名は種類/Issue番号-小文字kebab-caseを原則とする。main直接Push禁止。既存変更を上書きせず、対象ブランチ・差分・対象SHAを確認する。

コミットは Conventional Commits の type(scope): summary を基本とする（scope任意）。feat/fix/docs/refactor/test/ci/chore等。Issue番号・変更理由を追跡可能にし、一コミットは関連変更に限定する。

PRにはIssue、変更・影響、検証コマンド、対象SHA、期待/実結果（Pass/Fail/Not Run）、証跡、未実施理由と解消先を記載する。Issue参照は Refs #番号 とし、自動Closeを指示しない。本人の個別マージ承認・Issue Close承認を別々に取得する。CI未構築の移行期間に限り、AWS非依存の計画・基盤構築PRに基盤構築計画F02を適用する。対象SHA・適用可能なローカル検証（文書の静的検証、コードのLint・型・テスト・ビルド等）・結果・未実施理由・解消予定タスク・指摘解消を記録し、責任者の個別マージ承認を必須とする。実行可能な検査の失敗・必須未実施・証跡不足・指摘未解消はマージ不可。CI未構築はNot Runであり、CI成功やリリースGoを意味しない。INF-014〜016で必要Job/ci-gate・セキュリティ・Rulesetを整備し、全必須チェックの成功・失敗・skip/cancel・未実行の制御を実証後、責任者が移行終了を明示する。以降は例外なしの通常ゲートを適用し、故障・権限不足・プラン制限を理由にF02に戻らない。

## 3. 追跡と秘密

ソース、テスト、正式uv.lock/package-lock.json、設計、承認済み生成契約/型、秘密なしサンプルは追跡する。実.env、.envrc、.env~、.git-credentials、SSH秘密鍵、PostgreSQL認証ファイル（.pgpass/pgpass.conf）、その他の秘密鍵・認証ファイル・パスワードDB、圧縮SQLバックアップ、依存ディレクトリ、キャッシュ、ビルド、ローカルDB、バックアップ、生ログ・生証跡は追跡しない。例外の.env.exampleには実値を決して入れない。実際のキー名・接続設定はINF-007で確定する。.gitignoreは未追跡ファイルの除外であり、追跡済みファイルや履歴の秘密を消さない。公開前に差分と追跡一覧を確認し、疑わしい場合は送信せず責任者へ報告する。漏洩時は失効・ローテーションと履歴対策を別承認で行う。既存履歴の正式スキャン、Gitleaks自動化はINF-015。検査のために実秘密を生成・送信しない。

検証は git check-ignore --no-index で除外したい架空パスと追跡すべき架空パスを双方確認し、git diff --check と git check-attr を併用する。テストデータは架空とし、原本の個人パスや実設定を貼り付けない。

## 4. エディター・命名

UTF-8、LF、末尾改行、空白インデント（Python 4、その他原則2）。Markdownの意味を変える末尾空白は維持、Windows .bat/.cmd はCRLF、Makefileレシピはタブ。Gitはtext=autoでテキストを正規化し、既存承認済みドキュメントを一括renormalizeしない。PythonはPEP 8、snake_case、型ヒント、TypeScriptはstrict・camelCase、コンポーネントPascalCase。実際のLint/型ゲートと例外はINF-008/009で整備する。

## 5. 制約・判断

Phase 3のAWS非依存部分先行のみ。AWS作成・変更・削除、契約変更、AWS CD、GitHub保護設定の変更は別途承認。INF-002はアプリの起動やCI成功、製品の承認を意味しない。既承認要件、RTM、WBS、ADR-010の決定を変更しない。本書およびINF-002の整備差分はSTEP 5の責任者承認と再検証合格により正式承認済み。マージとIssue Closeは別承認。

## 改訂履歴

- 0.1（2026-12-31）：STEP 2全6件A、初期整備Draft。
- 0.2（2027-01-01）：STEP 5全5件A、R01〜R04対応。修正・再検証合格、正式承認済み。対象SHAは検証記録を参照。
