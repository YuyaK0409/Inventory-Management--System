# Backend

FastAPI開発基盤はINF-003、DB/AlembicはINF-005、品質基盤はINF-008/010で構築します。現時点では配置先のみで、起動可能なサービスはありません。

- app/：Pythonアプリケーション
- tests/：テスト
- migrations/：Alembicマイグレーション

正式な pyproject.toml と uv.lock はINF-003で作成・追跡します。詳細は[開発ルール](../docs/03_foundation/development-rules.md)。
