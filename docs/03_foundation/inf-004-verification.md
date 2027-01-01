# INF-004 Next.js開発基盤 検証記録

- Version: 0.2
- Status: Approved（STEP 5全5件A・修正後Linux再検証およびリモート照合合格、成果物承認のみ）
- Date: 2027-01-01 JST
- 管理: Issue #92 / WBS 3.4 / [基盤構築計画](foundation-plan.md) F02/F04/F05
- 対象ブランチ: feat/92-inf-004-nextjs-foundation
- 基準main: `a87f0fcaea7b2664e2fd1a3cc75bae8f4ae6148a`。対象コミットSHA・リモートファイル照合はPRとIssue #92に記録する。

## STEP 2 決定・適用範囲

責任者6件A：App Router/TypeScript strict、既承認版と正式lock、Next.js単体GET /health、最小画面・ローカル起動、同一origin API設計の維持（実通信はINF-006/007）、適用可能検証・専用Draft PR。業務機能・AWS・CD・保護設定は対象外。初期基盤を製品品質・Phase 3完了と混同しない。

具体版：Node.js 24.24.0、npm 11.21.3、Next.js 16.5.3、React/React DOM 19.3.0（INF-001承認済み）。追加候補 TypeScript 5.9.3、@types/node 24.19.5、@types/react / @types/react-dom 19.3.0 を直接固定。安定したTypeScript 5系を選択し、実ビルド・型検査で互換性を確認した。追加具体版のSTEP 5責任者判断・再検証は後述。正式lockは一時Smoke用lockと別物。

package-lock.json SHA256: `842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3`（lock生成直後、最終クリーン同期前後・起動後一致）。全依存のresolvedはnpm公開registry、integrityあり。Linux/Windows x64用SWC・sharp optional依存が存在。STEP 3時点のWindows同期は未実施（STEP 4で実測済み、後述）。

## STEP 3 初期検証（Linux x64隔離作業環境）

Node 24.24.0/npm 11.21.3で新規ディレクトリに最終ソースとlockのみコピーし再試験（2027-01-01 JST）。外部公開・DB接続・AWS操作なし。

| 検査 | 期待 | 実結果 | 判定 |
|---|---|---|---|
| npm ci | 正式lockから同期、lock不変 | 29パッケージ、SHA256一致 | Pass |
| npm ls --depth=0 | 直接依存7件が固定版 | 全7件一致（初回同期） | Pass |
| npm run typecheck | next typegen/tsc、strict | 型生成成功・終了0 | Pass |
| npm run build | 本番ビルド・型検査成功 | Compiled、静的トップ・動的health、終了0 | Pass |
| npm run start / npm run test:smoke | loopback:3000、HTTP 3件 | 3/3 Pass、停止・ポート閉鎖 | Pass |
| npm run dev / npm run test:smoke | loopback:3000、HTTP 3件 | 3/3 Pass、停止・ポート閉鎖 | Pass |
| GET /health | 200、空本文、no-store、Cookieなし | 開発・本番双方一致 | Pass |
| GET / | 200、HTMLにシステム名 | 両モード一致（DOM目視ではない） | Pass |
| GET /api/v1/health | 初期Next単体ではバックエンド偽装なし404 | 両モード404 | Pass |
| npm audit --audit-level=high | 重大/高脆弱性なし | 全重大度0、終了0（runtime/dev含む） | Pass |
| git check-ignore --no-index | 秘密・生成物を除外、lock/ソース/テストを追跡 | next-env.d.ts/node_modules/.next/tsbuildinfo/.env.local除外、指定追跡対象非除外 | Pass |
| git diff --check | 空白エラーなし | ステージ差分にエラーなし | Pass |

初回検証でNext.jsがfrontend/AGENTS.mdを生成した。既承認のルートAGENTS.md・版変更管理を保持するため `agentRules: false` と `experimental.agentUpgrade: false` を設定し、新規ディレクトリで再試験。AGENTS.md非生成・全適用検査再成功。npm auditやCI品質ゲートは無効化しない。環境固有のnpm「Unknown env config http-proxy」警告は残る（検査終了0、npm/プロジェクト設定に混入させない）。使用した一時スクリプト・生ログ・絶対パスは追跡しない。

## STEP 4 Windows実測・最終レビュー

対象HEAD `2cf847a54bc8fc545d057491a28e21c947d6ae8f`（2027-01-01 JST）。

| 検査 | 実結果・証跡の区分 | 判定 |
|---|---|---|
| clone・HEAD・Node/npm | 指定ブランチ・SHA一致、24.24.0/11.21.3、Git変更なし（責任者出力） | Pass |
| npm ci / npm ls --depth=0 | 28 install、直接依存7/7一致、正式lock不変（出力） | Pass |
| npm run typecheck / build | 型生成・型検査・ビルド成功、/ 静的・/health 動的（出力） | Pass |
| dev HTTP Smoke | 3/3・失敗0（出力） | Pass |
| start HTTP Smoke・本番初期画面 | 3/3・画面表示OK（責任者報告、コンソール出力未提示） | Pass（本人確認） |
| 最終 npm audit / SHA / Git / ポート | 既知脆弱性0、lock/HEAD一致、Git変更なし、3000 Listen出力なし（出力） | Pass（観測範囲） |
| dev個別画面目視、Cursor実設定 | 独立証跡なし | Not Run |

[最終レビュー R01〜R05](https://github.com/YuyaK0409/Inventory-Management--System/pull/109#issuecomment-8280001269)：Smoke本文判定・再現手順・追加版管理・証跡の強化を提示。責任者STEP 5全5件A（2027-01-01 JST）。

## STEP 5 指摘対応・再検証

- R01: HTTP 200の直接応答（redirect manual）、HTML Content-Type、main内のh1と業務機能未提供本文を確認。タイトルのみを合格にしない。healthの空本文/no-store/Cookieなし、API未接続404は維持。
- R02: frontend/README.md に対象SHA・正式lockの期待値照合、失敗時中断、port競合/解放確認、dev停止後に改めてbuildしてstart、両モード目視/Smokeと最終照合を明記。Windows手順の実行は修正前実測と区別し、修正後はNot Run（PowerShell実行環境なし）。
- R03: 追加候補のTS 5.9.3、@types/node 24.19.5、@types/react・react-dom 19.3.0、既承認版とlock不変。agentRules/agentUpgrade無効と監査維持を版管理へ記録。
- R04/R05: 証跡区分・後続管理を維持。責任者承認と修正後適用検査結果・リモート照合により正式承認。

修正後Linux x64隔離環境：手元の作業コピーは修正前HEADの関連15ファイルのblob SHA一致確認後に編集。Node 24.24.0/npm 11.21.3、クリーン npm ci 29 install、直接依存7/7固定版一致、次の検査を実行した。

| 検査 | 実結果 | 判定 |
|---|---|---|
| typecheck | next typegen / tsc strict 終了0 | Pass |
| dev起動 / Smoke / 停止 | 3/3、port閉鎖 | Pass |
| dev停止後 npm run build | 成功、/ 静的 /health 動的 | Pass |
| start起動 / Smoke / 停止 | 3/3、port閉鎖 | Pass |
| 異常検出（隔離仮応答・タイトルのみ） | root失敗、2/3合格・1失敗、非0 | Pass（期待された失敗） |
| 異常検出（隔離仮応答・HTTP 302） | root失敗、2/3合格・1失敗、非0 | Pass（期待された失敗） |
| npm audit --audit-level=high | runtime/dev全重大度0、終了0 | Pass |
| lock SHA256 | 842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3 前後一致 | Pass |
| Git除外・差分 | 指定秘密/生成物除外・追跡対象非除外、git diff --check 成功、追加AGENTS非生成 | Pass |

仮応答用の一時スクリプト・生ログは追跡しない。実アプリの検証と区別する。環境固有npm http-proxy警告は抑制せず、終了0。npm major更新通知は採用しない。Windowsで修正後テスト/READMEを再実行したとはしない。適用必須の修正後検査はLinuxで合格、Windowsの修正前検証は上記の通り。修正後Windows再実行は次回PC/INF-009に引き継ぐ。

## 残存・後続管理

| 残存事項 | 判定 | 解消先 |
|---|---|---|
| 修正後Windows再実行・開発モード個別画面目視 | Not Run | 次回PC/INF-009（修正前実測・本番目視はSTEP 4参照） |
| Cursor実設定 | Not Run | INF-009 |
| Compose・実プロキシ・サーバー実行時設定、Cookie/CSRF、実API/DB | Not Run | INF-006/007/010 |
| ESLint、Vitest、Testing Library、意図的失敗検出 | Not Run | INF-009 |
| 契約・型生成・Playwright E2E | Not Run | INF-011/012 |
| 証跡保管・CI・正式スキャン/イメージ・ゲート | Not Run | INF-013〜016 |

STEP 5全5件Aの決定に基づき指摘修正・Linux再検証合格。修正HEAD `0a791d89c8976cf72fd13c9b132c4695ce7e89bc` の変更4/4・関連15/15内容一致、main不変を確認。INF-004成果物・追加具体版を正式承認（STEP 5全5件A、2027-01-01 JST）。最終承認記録のみのコミットのSHAはPR/Issueに記録する。必須失敗・証跡不足を成功にしない。CI未構築のF02限定、マージは個別承認。Issue #92 Open/In Progress、見積2.1h、実績・終了日は未確定。AWS作成・変更・削除、契約変更、AWS CD、mainマージ、Issue Close、リポジトリ保護設定変更は行わない。
