# Sitemap URL Collector

sitemap.xmlファイルを再帰的にクロールし、すべてのURLとメタデータをCSV形式で収集するPythonツールです。

## 主な機能

- sitemap.xmlの再帰的クローリング
- URL、最終更新日、優先度をCSV出力
- Rich Liveによるリアルタイム進行状況表示
- ストリーミング出力（メモリ効率）
- クールダウン機能（サーバー負荷軽減）
- 詳細なエラーハンドリング
- 自動ログ記録（`log/`ディレクトリ）

## インストール

```bash
pip install -r requirements.txt
```

**依存関係**: Python 3.6+, requests, rich

## 使い方

### 基本的な使い方

```bash
python main.py https://example.com/sitemap.xml
```

出力ファイルは自動的に `output/sitemap_YYYYMMDD_HHMMSS.csv` に保存されます。  
ログは `log/sitemap_YYYYMMDD_HHMMSS.log` に記録されます。

### オプション

```bash
# 出力ファイル名を指定
python main.py https://example.com/sitemap.xml -o result.csv

# タイムアウトを60秒に設定
python main.py https://example.com/sitemap.xml -t 60

# クールダウンを10秒に設定
python main.py https://example.com/sitemap.xml -c 10
```

- `-o, --output`: 出力CSVファイルのパス（デフォルト: `output/sitemap_YYYYMMDD_HHMMSS.csv`）
- `-t, --timeout`: HTTPタイムアウト時間（秒）（デフォルト: 30）
- `-c, --cooldown`: リクエスト間の待機時間（秒）（デフォルト: 5.0）

## 出力形式

| カラム名 | 説明 |
|----------|------|
| url | ページのURL |
| lastmod | 最終更新日（存在する場合） |
| priority | 優先度（存在する場合） |
| sitemap_source | このURLが記載されていたsitemap.xmlのURL |

## プロジェクト構造

```
sitemap_url_collector/
├── sitemap_collector/
│   ├── collector.py        # メイン処理
│   ├── fetcher.py          # HTTP取得
│   ├── parser.py           # XML解析
│   ├── exporter.py         # CSV出力
│   ├── progress_tracker.py # 進行状況追跡
│   ├── live_ui.py          # Rich Live UI
│   └── cli.py              # CLI
├── output/                 # CSV出力先（自動生成）
├── log/                    # ログ保存先（自動生成）
├── main.py
├── requirements.txt
└── README.md
```

## 技術仕様

### 処理フロー

1. sitemap.xmlをHTTP取得
2. XMLパース → `<sitemap>`と`<url>`要素を抽出
3. 発見した`<sitemap>`を再帰的に処理
4. `<url>`データを即座にCSVに書き込み（ストリーミング）
5. Rich Liveでリアルタイム進行状況を表示

### エラーハンドリング

- HTTPステータス監視（200以外を記録）
- ネットワークエラー分類（Timeout、ConnectionError等）
- XMLパースエラー検出
- ファイルI/Oエラー処理
- データ整合性チェック

すべてのエラーは処理完了後にまとめて表示されます。

### モジュール設計

- **データ層**: `progress_tracker.py` - 統計情報管理
- **ビジネスロジック層**: `collector.py` - 処理フロー制御
- **プレゼンテーション層**: `live_ui.py` - UI表示

## トラブルシューティング

**タイムアウトが頻発する場合**
```bash
python main.py <url> -t 60
```

**サーバーから制限される場合**
```bash
python main.py <url> -c 10
```

## ライセンス

MIT License

## 更新履歴

### v1.0.0 (2026-01-06)
- 初回リリース
