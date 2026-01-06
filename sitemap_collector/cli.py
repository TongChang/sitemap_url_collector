"""
CLI Module
コマンドラインインターフェースを提供
"""

import sys
import os
import logging
import argparse
from datetime import datetime
from .collector import SitemapCollector


def create_parser() -> argparse.ArgumentParser:
    """
    コマンドライン引数のパーサーを作成

    Returns:
        引数パーサー
    """
    parser = argparse.ArgumentParser(
        description="Recursively crawl sitemap.xml files and extract all URLs with metadata.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://example.com/sitemap.xml
  %(prog)s https://example.com/sitemap.xml -o output.csv
  %(prog)s https://example.com/sitemap.xml --timeout 60
        """,
    )

    parser.add_argument(
        "sitemap_url", help="Base sitemap.xml URL to start crawling from"
    )

    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output CSV file path (default: output/sitemap_YYYYMMDD_HHMMSS.csv)",
    )

    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=30,
        help="HTTP request timeout in seconds (default: 30)",
    )

    parser.add_argument(
        "-c",
        "--cooldown",
        type=float,
        default=5.0,
        help="Cooldown time between requests in seconds (default: 5.0)",
    )

    return parser


def main() -> None:
    """メイン関数"""
    parser = create_parser()
    args = parser.parse_args()

    # 出力ファイル名の生成
    if args.output is None:
        # outputディレクトリを作成
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

        # 現在時刻でファイル名を生成
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(output_dir, f"sitemap_{timestamp}.csv")
    else:
        output_file = args.output
    
    # logディレクトリを作成
    log_dir = "log"
    os.makedirs(log_dir, exist_ok=True)
    
    # ログファイル名を生成
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"sitemap_{timestamp}.log")
    
    # ロガーの設定
    logger = logging.getLogger('sitemap_collector')
    logger.setLevel(logging.INFO)
    
    # ファイルハンドラ（簡潔な1行形式）
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    print(f"\n{'='*60}")
    print(f"🚀 Sitemap URL Collector")
    print(f"{'='*60}")
    print(f"🎯 ターゲット: {args.sitemap_url}")
    print(f"💾 出力ファイル: {output_file}")
    print(f"📝 ログファイル: {log_file}")
    print(f"⏱️  タイムアウト: {args.timeout}秒")
    print(f"⏸️  クールダウン: {args.cooldown}秒")
    print(f"{'='*60}\n")

    try:
        collector = SitemapCollector(
            args.sitemap_url, 
            timeout=args.timeout, 
            cooldown=args.cooldown,
            logger=logger
        )
        collector.collect(output_file)
    except KeyboardInterrupt:
        print("\n\n⚠️  ユーザーによって中断されました", file=sys.stderr)
        logger.warning("INTERRUPTED by_user=True")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ エラー: {e}", file=sys.stderr)
        logger.error(f"ERROR message={str(e)}")
        sys.exit(1)
    finally:
        # ロガーのクリーンアップ
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


if __name__ == "__main__":
    main()
