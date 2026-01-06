"""
XML Parser Module
sitemap.xmlのXMLをパースしてURL情報を抽出する処理を担当
"""

import sys
from xml.etree import ElementTree as ET
from typing import List, Dict, Tuple, Optional


class SitemapParser:
    """sitemap.xmlをパースするクラス"""

    # XML名前空間の定義
    NAMESPACES = {
        "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
        "ns": "http://www.sitemaps.org/schemas/sitemap/0.9",
    }

    def __init__(self):
        self.parse_errors: List[Dict[str, str]] = []  # パースエラーのリスト

    def parse(
        self, xml_content: str, source_url: str = "unknown"
    ) -> Tuple[List[str], List[Dict[str, str]]]:
        """
        sitemap.xmlをパースして、sitemapリストとURLリストを抽出

        Args:
            xml_content: パースするXMLの文字列
            source_url: XMLの取得元URL（エラー報告用）

        Returns:
            (sitemapのURLリスト, URLデータの辞書リスト)のタプル
            URLデータには'url', 'lastmod', 'priority'が含まれる
        """
        if not xml_content:
            return [], []

        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as e:
            error_msg = f"不正なXML形式: {str(e)}"
            self.parse_errors.append(
                {
                    "url": source_url,
                    "error": error_msg,
                    "line": str(e.position[0]) if hasattr(e, "position") else "unknown",
                }
            )
            print(f"{source_url} のXMLパースエラー: {error_msg}", file=sys.stderr)
            return [], []
        except Exception as e:
            error_msg = f"XMLパース中に予期しないエラー: {str(e)}"
            self.parse_errors.append(
                {"url": source_url, "error": error_msg, "line": "unknown"}
            )
            print(f"{source_url} のXMLパースエラー: {error_msg}", file=sys.stderr)
            return [], []

        sitemap_urls = self._extract_sitemap_urls(root)
        url_data = self._extract_url_data(root)

        return sitemap_urls, url_data

    def _extract_sitemap_urls(self, root: ET.Element) -> List[str]:
        """
        <sitemap>タグからURLを抽出

        Args:
            root: XMLのルート要素

        Returns:
            sitemapのURLリスト
        """
        sitemap_urls = []

        # 名前空間ありでsitemapタグを検索
        sitemaps = root.findall(".//sm:sitemap", self.NAMESPACES)
        if not sitemaps:
            # 名前空間なしでも試す
            sitemaps = root.findall(".//sitemap")

        for sitemap in sitemaps:
            loc = sitemap.find("sm:loc", self.NAMESPACES)
            if loc is None:
                loc = sitemap.find("loc")

            if loc is not None and loc.text:
                sitemap_urls.append(loc.text.strip())

        return sitemap_urls

    def _extract_url_data(self, root: ET.Element) -> List[Dict[str, str]]:
        """
        <url>タグからURL情報を抽出

        Args:
            root: XMLのルート要素

        Returns:
            URLデータの辞書リスト
        """
        url_data_list = []

        # 名前空間ありでurlタグを検索
        urls = root.findall(".//sm:url", self.NAMESPACES)
        if not urls:
            # 名前空間なしでも試す
            urls = root.findall(".//url")

        for url_elem in urls:
            loc = self._find_element(url_elem, "loc")
            lastmod = self._find_element(url_elem, "lastmod")
            priority = self._find_element(url_elem, "priority")

            if loc is not None and loc.text:
                url_data = {
                    "url": loc.text.strip(),
                    "lastmod": (
                        lastmod.text.strip()
                        if lastmod is not None and lastmod.text
                        else ""
                    ),
                    "priority": (
                        priority.text.strip()
                        if priority is not None and priority.text
                        else ""
                    ),
                }
                url_data_list.append(url_data)

        return url_data_list

    def _find_element(self, parent: ET.Element, tag: str) -> Optional[ET.Element]:
        """
        名前空間を考慮して要素を検索

        Args:
            parent: 親要素
            tag: 検索するタグ名

        Returns:
            見つかった要素、見つからない場合はNone
        """
        # 名前空間ありで検索
        elem = parent.find(f"sm:{tag}", self.NAMESPACES)
        if elem is None:
            # 名前空間なしで検索
            elem = parent.find(tag)
        return elem

    def print_error_summary(self) -> None:
        """XMLパースエラーのサマリーを出力"""
        if self.parse_errors:
            print("\n" + "=" * 60, file=sys.stderr)
            print("エラーサマリー: XMLパースエラー", file=sys.stderr)
            print("=" * 60, file=sys.stderr)
            for error in self.parse_errors:
                print(f"  URL: {error['url']}", file=sys.stderr)
                print(f"  エラー: {error['error']}", file=sys.stderr)
                if error.get("line") and error["line"] != "unknown":
                    print(f"  行: {error['line']}", file=sys.stderr)
                print("-" * 60, file=sys.stderr)
