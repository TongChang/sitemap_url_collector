"""
Sitemap URL Collector
Recursively crawls sitemap.xml files and extracts all URLs with metadata.
"""

from .collector import SitemapCollector

__version__ = '1.0.0'
__all__ = ['SitemapCollector']
