"""
Progress Tracker Module
進行状況と統計情報を追跡するモジュール
"""

from datetime import datetime, timedelta
from typing import Set


class ProgressTracker:
    """進行状況と統計情報を追跡するクラス"""

    def __init__(self, cooldown: float = 5.0):
        """
        Args:
            cooldown: リクエスト間のクールダウン時間（秒）
        """
        self.cooldown = cooldown
        self.start_time: datetime = datetime.now()
        
        # sitemap追跡
        self.discovered_sitemaps: Set[str] = set()
        self.processed_count: int = 0
        self.current_url: str = ""
        
        # URL収集数
        self.collected_urls: int = 0

    def add_discovered_sitemap(self, url: str) -> None:
        """新しいsitemapを発見リストに追加"""
        self.discovered_sitemaps.add(url)

    def mark_processing(self, url: str) -> None:
        """現在処理中のURLを設定"""
        self.current_url = url

    def mark_processed(self) -> None:
        """処理完了をマーク"""
        self.processed_count += 1

    def add_collected_urls(self, count: int) -> None:
        """収集したURL数を追加"""
        self.collected_urls += count

    @property
    def total_sitemaps(self) -> int:
        """発見したsitemap総数"""
        return len(self.discovered_sitemaps)

    @property
    def remaining_sitemaps(self) -> int:
        """残りのsitemap数"""
        return self.total_sitemaps - self.processed_count

    @property
    def progress_percentage(self) -> float:
        """進行率（パーセント）"""
        if self.total_sitemaps == 0:
            return 0.0
        return (self.processed_count / self.total_sitemaps) * 100

    @property
    def elapsed_time(self) -> timedelta:
        """経過時間"""
        return datetime.now() - self.start_time

    @property
    def estimated_completion_time(self) -> datetime:
        """完了予測時刻"""
        estimated_seconds = self.remaining_sitemaps * self.cooldown
        return datetime.now() + timedelta(seconds=estimated_seconds)

    @property
    def eta_string(self) -> str:
        """完了予測時刻の文字列表現"""
        if self.remaining_sitemaps > 0:
            return self.estimated_completion_time.strftime('%Y-%m-%d %H:%M:%S')
        return "完了間近"

    def get_log_dict(self) -> dict:
        """ログ出力用の辞書を生成"""
        return {
            "processed": self.processed_count,
            "total": self.total_sitemaps,
            "remaining": self.remaining_sitemaps,
            "percentage": f"{self.progress_percentage:.1f}",
            "eta": self.estimated_completion_time.isoformat() if self.remaining_sitemaps > 0 else "N/A"
        }
