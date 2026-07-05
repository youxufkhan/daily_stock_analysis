# -*- coding: utf-8 -*-
"""
===================================
数据源策略层 - 包初始化 (PSX Exclusive)
===================================

本包实现策略模式管理多个数据源，实现：
1. 统一的数据获取接口
2. 自动故障切换
3. 防封禁流控策略

数据源优先级（动态调整）：
1. PsxFetcher (Priority 0) - Pakistan Stock Exchange data fetcher

提示：优先级数字越小越优先，同优先级按初始化顺序排列
"""

from .base import BaseFetcher, DataFetcherManager
from .psx_fetcher import PsxFetcher

__all__ = [
    'BaseFetcher',
    'DataFetcherManager',
    'PsxFetcher',
]
