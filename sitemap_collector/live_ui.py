"""
Live UI Module
Rich Liveを使用した表示管理モジュール
"""

from rich.console import Console
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from .progress_tracker import ProgressTracker


class LiveUI:
    """Rich Liveを使用した表示管理クラス"""

    def __init__(self, tracker: ProgressTracker):
        """
        Args:
            tracker: 進行状況トラッカー
        """
        self.tracker = tracker
        self.console = Console()
        self.live: Live = None

    def _generate_panel(self) -> Panel:
        """表示用のパネルを生成"""
        # テーブルを作成
        table = Table.grid(padding=(0, 2))
        table.add_column(style="cyan", justify="right")
        table.add_column(style="white")
        
        # 現在処理中のURL
        current_url_display = self.tracker.current_url[:80] + "..." if len(self.tracker.current_url) > 80 else self.tracker.current_url
        table.add_row("🔍 現在処理中", Text(current_url_display, style="dim"))
        table.add_row("", "")
        
        # 進行状況
        table.add_row("📊 進行状況", f"{self.tracker.processed_count}/{self.tracker.total_sitemaps} ({self.tracker.progress_percentage:.1f}%)")
        table.add_row("📄 残りsitemap", f"{self.tracker.remaining_sitemaps}件")
        table.add_row("✅ 収集済みURL", f"{self.tracker.collected_urls}件")
        table.add_row("", "")
        
        # 時間情報
        elapsed_str = str(self.tracker.elapsed_time).split('.')[0]
        table.add_row("⏱️  経過時間", elapsed_str)
        table.add_row("🎯 完了目安", self.tracker.eta_string)
        table.add_row("", "")
        
        # プログレスバー
        progress_bar = "█" * int(self.tracker.progress_percentage / 2) + "░" * (50 - int(self.tracker.progress_percentage / 2))
        table.add_row("", f"[cyan]{progress_bar}[/cyan]")
        
        return Panel(
            table,
            title="[bold blue]🔍 Sitemap収集中[/bold blue]",
            border_style="blue",
            padding=(1, 2)
        )

    def start(self):
        """Live表示を開始"""
        self.live = Live(self._generate_panel(), refresh_per_second=4, console=self.console)
        self.live.start()

    def update(self):
        """Live表示を更新"""
        if self.live:
            self.live.update(self._generate_panel())

    def stop(self):
        """Live表示を停止"""
        if self.live:
            self.live.stop()

    def show_completion(self, output_file: str):
        """完了パネルを表示"""
        self.console.print()
        self.console.print(Panel(
            f"[bold green]✅ 処理完了[/bold green]\n\n"
            f"[cyan]📊 処理したsitemap数:[/cyan] {self.tracker.processed_count}\n"
            f"[cyan]📄 収集したURL数:[/cyan] {self.tracker.collected_urls}\n"
            f"[cyan]💾 出力ファイル:[/cyan] {output_file}\n"
            f"[cyan]⏱️  総実行時間:[/cyan] {self.tracker.elapsed_time}",
            title="🎉 完了",
            border_style="green"
        ))
