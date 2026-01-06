"""
Sitemap Collector Module
sitemap.xmlを再帰的にクロールしてURL情報を収集するメインロジック
"""

import logging
from typing import Set, Optional

from .fetcher import SitemapFetcher
from .parser import SitemapParser
from .exporter import CsvExporter
from .progress_tracker import ProgressTracker
from .live_ui import LiveUI


class SitemapCollector:
    """sitemap.xmlを再帰的にクロールしてURLを収集するクラス"""

    def __init__(self, base_url: str, timeout: int = 30, cooldown: float = 5.0, logger: Optional[logging.Logger] = None):
        """
        Args:
            base_url: 開始するsitemap.xmlのURL
            timeout: HTTPリクエストのタイムアウト時間（秒）
            cooldown: リクエスト後の待機時間（秒）
            logger: ロガーインスタンス
        """
        self.base_url = base_url
        self.visited_sitemaps: Set[str] = set()
        self.logger = logger or logging.getLogger(__name__)

        # 各モジュールのインスタンスを生成
        self.fetcher = SitemapFetcher(timeout=timeout, cooldown=cooldown)
        self.parser = SitemapParser()
        self.exporter = CsvExporter()
        self.tracker = ProgressTracker(cooldown=cooldown)
        self.ui: Optional[LiveUI] = None

    def collect(self, output_file: str) -> None:
        """
        収集を開始してファイルに逐次書き込む

        Args:
            output_file: 出力先のCSVファイルパス
        """
        self.logger.info(f"START base_url={self.base_url} output={output_file}")

        # CSVファイルを初期化（ヘッダー書き込み）
        self.exporter.initialize_file(output_file)

        # 開始URLを追加
        self.tracker.add_discovered_sitemap(self.base_url)

        # UIを初期化して開始
        self.ui = LiveUI(self.tracker)
        self.ui.start()

        try:
            # sitemap処理を開始
            self._process_sitemap(self.base_url)
        finally:
            # UIを停止
            self.ui.stop()

        # すべてのエラーサマリーを出力
        self._print_error_summaries()

        # 最終的な統計を表示
        self.ui.show_completion(output_file)
        
        # データ整合性チェック
        if self.tracker.collected_urls != self.exporter.total_exported:
            self.logger.warning(
                f"DATA_INCONSISTENCY tracker_urls={self.tracker.collected_urls} "
                f"exporter_total={self.exporter.total_exported}"
            )
        
        self.logger.info(
            f"COMPLETE processed_sitemaps={self.tracker.processed_count} "
            f"collected_urls={self.tracker.collected_urls} "
            f"exported_total={self.exporter.total_exported} output={output_file}"
        )

    def _print_error_summaries(self) -> None:
        """すべてのエラーサマリーを集約して出力"""
        # HTTPリクエストエラー
        self.fetcher.print_error_summary()

        # 非200レスポンスの警告
        self.fetcher.print_non_200_warnings()

        # XMLパースエラー
        self.parser.print_error_summary()

    def _process_sitemap(self, url: str) -> None:
        """
        sitemap.xmlを処理（重複チェック付き）

        Args:
            url: 処理するsitemap.xmlのURL
        """
        # 既に処理済みのsitemapはスキップ
        if url in self.visited_sitemaps:
            return

        self.visited_sitemaps.add(url)

        # 現在処理中のURLを更新
        self.tracker.mark_processing(url)
        self.ui.update()
        self.logger.info(f"FETCH url={url}")

        # XMLを取得
        xml_content = self.fetcher.fetch(url)
        if not xml_content:
            # 取得失敗でも処理済みとしてカウント
            self.tracker.mark_processed()
            self.ui.update()
            self.logger.warning(f"FETCH_FAILED url={url}")
            return

        # XMLをパース
        sitemap_urls, url_data_list = self.parser.parse(xml_content, source_url=url)

        # URL情報を即座にファイルに書き込む（メモリ節約）
        if url_data_list:
            # sitemap_sourceを追加
            for url_data in url_data_list:
                url_data["sitemap_source"] = url
            # ファイルに追記
            try:
                self.exporter.append_rows(url_data_list, filename=self.exporter.current_file)
                # 統計更新（成功時のみ）
                self.tracker.add_collected_urls(len(url_data_list))
                self.logger.info(f"COLLECTED url_count={len(url_data_list)} source={url}")
            except Exception as e:
                # 書き込み失敗をログに記録して継続
                self.logger.error(f"EXPORT_FAILED url_count={len(url_data_list)} source={url} error={str(e)}")
                # trackerには追加しない（整合性維持）

        # 新しく発見したsitemapを追加
        for nested_url in sitemap_urls:
            if nested_url not in self.tracker.discovered_sitemaps:
                self.tracker.add_discovered_sitemap(nested_url)
                self.logger.info(f"DISCOVER_SITEMAP url={nested_url}")

        # 現在のsitemapの処理完了
        self.tracker.mark_processed()
        self.ui.update()
        
        # ログに進行状況を記録
        log_dict = self.tracker.get_log_dict()
        self.logger.info(
            f"PROGRESS processed={log_dict['processed']} total={log_dict['total']} "
            f"remaining={log_dict['remaining']} percentage={log_dict['percentage']} "
            f"eta={log_dict['eta']}"
        )

        # ネストされたsitemapを再帰的に処理
        for nested_url in sitemap_urls:
            self._process_sitemap(nested_url)
