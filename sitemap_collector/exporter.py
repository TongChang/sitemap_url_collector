"""
CSV Exporter Module
収集したURL情報をCSVファイルに出力する処理を担当
"""

import csv
import sys
from typing import List, Dict


class CsvExporter:
    """CSV出力を担当するクラス"""

    FIELDNAMES = ["url", "lastmod", "priority", "sitemap_source"]

    def __init__(self):
        self.total_exported = 0  # 出力した総数をカウント
        self.current_file = ""  # 現在の出力ファイル

    def initialize_file(self, filename: str) -> None:
        """
        CSVファイルを初期化してヘッダーを書き込む

        Args:
            filename: 出力先のファイル名
        """
        self.current_file = filename
        try:
            with open(filename, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.FIELDNAMES)
                writer.writeheader()
            self.total_exported = 0
        except Exception as e:
            error_msg = f"{filename} の初期化中にエラー: {str(e)}"
            print(f"エラー: {error_msg}", file=sys.stderr)
            raise

    def append_rows(self, url_data_list: List[Dict[str, str]], filename: str) -> None:
        """
        CSVファイルに行を追記

        Args:
            url_data_list: URL情報の辞書リスト
            filename: 出力先のファイル名
        """
        if not url_data_list:
            return

        try:
            with open(filename, "a", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.FIELDNAMES)
                for url_data in url_data_list:
                    writer.writerow(url_data)

            self.total_exported += len(url_data_list)
        except PermissionError:
            error_msg = f"アクセスが拒否されました: {filename} に書き込めません"
            print(f"エラー: {error_msg}", file=sys.stderr)
            print(
                "ファイルのアクセス権を確認するか、別の出力先を選択してください。",
                file=sys.stderr,
            )
            raise
        except OSError as e:
            error_msg = f"{filename} への書き込み中にOSエラー: {str(e)}"
            print(f"エラー: {error_msg}", file=sys.stderr)
            print(
                "ディスク容量不足または無効なファイルパスの可能性があります。",
                file=sys.stderr,
            )
            raise
        except Exception as e:
            error_msg = f"{filename} への書き込み中に予期しないエラー: {str(e)}"
            print(f"エラー: {error_msg}", file=sys.stderr)
            raise

    def export(self, url_data_list: List[Dict[str, str]], filename: str) -> None:
        """
        収集したURLデータをCSVファイルに出力（後方互換性のため残存）

        Args:
            url_data_list: URL情報の辞書リスト
            filename: 出力先のファイル名
        """
        if not url_data_list:
            print("URLが収集されませんでした。", file=sys.stderr)
            return

        try:
            self.initialize_file(filename)
            self.append_rows(url_data_list, filename)
            print(f"\n{len(url_data_list)}件のURLを {filename} に出力しました")
        except Exception:
            # エラーは既にappend_rowsで処理されている
            raise
