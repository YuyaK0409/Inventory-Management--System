# INF-004 Next.js開発基盤 検証記録

- Version: 0.1
- Status: Draft（STEP 3初期検証。Windows実測・責任者最終レビュー待ち）
- Date: 2027-01-01 JST
- 管理: Issue #92 / WBS 3.4 / [基盤構築計画](foundation-plan.md) F02/F04/F05
- 対象ブランチ: feat/92-inf-004-nextjs-foundation
- 基準main: `a87f0fcaea7b2664e2fd1a3cc75bae8f4ae6148a`。対象コミットSHA・リモートファイル照合はPRとIssue #92に記録する。

## STEP 2 決定・適用範囲

責任者6件A：App Router/TypeScript strict、既承認版と正式lock、Next.js単体GET /health、最小画面・ローカル起動、同一origin API設計の維持（実通信はINF-006/007）、適用可能検証・専用Draft PR。業務機能・AWS・CD・保護設定は対象外。初期基盤を製品品質・Phase 3完了と混同しない。

具体版：Node.js 24.24.0、npm 11.21.3、Next.js 16.5.3、React/React DOM 19.3.0（INF-001承認済み）。追加候補 TypeScript 5.9.3、@types/node 24.19.5、@types/react / @types/react-dom 19.3.0 を直接固定。安定したTypeScript 5系を選択し、実ビルド・型検査で互換性を確認した。追加具体版の正式承認はSTEP 5責任者判断。正式lockは一時Smoke用lockと別物。

package-lock.json SHA256: `842907ecda00909ae353239306516586868e2b6c0d4aac79656ae477d8f40fd3`（lock生成直後、最終クリーン同期前後・起動後一致）。全依存のresolvedはnpm公開registry、integrityあり。Linux/Windows x64用SWC・sharp optional依存が存在。Windows実際の同期は未実施。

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

## 残存・後続管理

| 残存事項 | 判定 | 解消先 |
|---|---|---|
| Windows実機の正式lock同期・型・ビルド・両モード動作/停止・監査・画面目視 | Not Run | STEP 4（責任者PowerShell） |
| Cursor実設定 | Not Run | STEP 4/INF-009 |
| Compose・実プロキシ・サーバー実行時設定、Cookie/CSRF、実API/DB | Not Run | INF-006/007/010 |
| ESLint、Vitest、Testing Library、意図的失敗検出 | Not Run | INF-009 |
| 契約・型生成・Playwright E2E | Not Run | INF-011/012 |
| 証跡保管・CI・正式スキャン/イメージ・ゲート | Not Run | INF-013〜016 |

STEP 4の責任者検証と最終レビュー後、STEP 5で指摘修正・再検証・正式承認を判定する。必須失敗・証跡不足を成功にしない。CI未構築のF02限定、マージは個別承認。Issue #92 Open/In Progress、見積2.1h、実績・終了日は未確定。AWS作成・変更・削除、契約変更、AWS CD、mainマージ、Issue Close、リポジトリ保護設定変更は行わない。
