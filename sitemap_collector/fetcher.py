"""
HTTP Fetcher Module
sitemap.xmlをHTTPリクエストで取得する処理を担当
"""

import sys
import time
import requests
from requests.exceptions import (
    Timeout,
    ConnectionError,
    TooManyRedirects,
    RequestException,
)
from typing import Optional, List, Tuple, Dict


class SitemapFetcher:
    """sitemap.xmlをHTTPで取得するクラス"""

    def __init__(self, timeout: int = 30, cooldown: float = 5.0):
        """
        Args:
            timeout: HTTPリクエストのタイムアウト時間（秒）
            cooldown: リクエスト後の待機時間（秒）
        """
        self.timeout = timeout
        self.cooldown = cooldown
        self.request_count = 0
        self.non_200_responses: List[Tuple[str, int]] = []  # (URL, status_code)のリスト
        self.request_errors: List[Dict[str, str]] = []  # エラー情報のリスト

    def fetch(self, url: str) -> Optional[str]:
        """
        指定されたURLからsitemap.xmlを取得

        Args:
            url: 取得するsitemap.xmlのURL

        Returns:
            取得したXMLの文字列。失敗した場合はNone
        """
        # 2回目以降のリクエストの前にクールタイムを設ける
        if self.request_count > 0:
            time.sleep(self.cooldown)

        try:
            response = requests.get(url, timeout=self.timeout)
            self.request_count += 1

            # ステータスコードが200以外の場合は記録してスキップ
            if response.status_code != 200:
                self.non_200_responses.append((url, response.status_code))
                print(f"{url} をスキップ: HTTP {response.status_code}", file=sys.stderr)
                return None

            return response.text
        except Timeout:
            error_msg = "リクエストがタイムアウトしました"
            self.request_errors.append(
                {"url": url, "error_type": "Timeout", "message": error_msg}
            )
            print(f"{url} の取得エラー: {error_msg}", file=sys.stderr)
            return None
        except ConnectionError as e:
            error_msg = (
                "接続に失敗しました（ネットワークに到達できないか、DNS解決失敗）"
            )
            self.request_errors.append(
                {"url": url, "error_type": "ConnectionError", "message": str(e)}
            )
            print(f"{url} の取得エラー: {error_msg}", file=sys.stderr)
            return None
        except TooManyRedirects:
            error_msg = "リダイレクトが多すぎます"
            self.request_errors.append(
                {"url": url, "error_type": "TooManyRedirects", "message": error_msg}
            )
            print(f"{url} の取得エラー: {error_msg}", file=sys.stderr)
            return None
        except RequestException as e:
            error_msg = f"HTTPリクエストが失敗しました: {str(e)}"
            self.request_errors.append(
                {"url": url, "error_type": "RequestException", "message": error_msg}
            )
            print(f"{url} の取得エラー: {error_msg}", file=sys.stderr)
            return None
        except Exception as e:
            error_msg = f"予期しないエラー: {str(e)}"
            self.request_errors.append(
                {"url": url, "error_type": "UnexpectedException", "message": error_msg}
            )
            print(f"{url} の取得エラー: {error_msg}", file=sys.stderr)
            return None

    def print_non_200_warnings(self) -> None:
        """200以外のレスポンスがあった場合に警告を出力"""
        if self.non_200_responses:
            print("\n" + "=" * 60, file=sys.stderr)
            print("警告: 以下のURLが200以外のレスポンスを返しました:", file=sys.stderr)
            print("=" * 60, file=sys.stderr)
            for url, status_code in self.non_200_responses:
                print(f"  URL: {url}", file=sys.stderr)
                print(f"  レスポンス: {status_code}", file=sys.stderr)
                print("-" * 60, file=sys.stderr)

    def print_error_summary(self) -> None:
        """すべてのエラーのサマリーを出力"""
        if self.request_errors:
            print("\n" + "=" * 60, file=sys.stderr)
            print("エラーサマリー: ネットワーク/リクエストエラー", file=sys.stderr)
            print("=" * 60, file=sys.stderr)

            # エラータイプごとにグループ化
            error_by_type: Dict[str, List[Dict[str, str]]] = {}
            for error in self.request_errors:
                error_type = error["error_type"]
                if error_type not in error_by_type:
                    error_by_type[error_type] = []
                error_by_type[error_type].append(error)

            for error_type, errors in error_by_type.items():
                print(f"\n{error_type} ({len(errors)}件):", file=sys.stderr)
                for error in errors:
                    print(f"  URL: {error['url']}", file=sys.stderr)
                    if error.get("message"):
                        print(f"  詳細: {error['message']}", file=sys.stderr)
                    print("-" * 60, file=sys.stderr)
