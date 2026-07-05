# -*- coding: utf-8 -*-
"""
Market region configuration (PSX Exclusive)

Defines index symbols, news search queries, and prompt hints for the Pakistan Stock Exchange.
"""

from dataclasses import dataclass
from typing import List


@dataclass
class MarketProfile:
    """Market region configuration"""

    region: str  # "pk"
    mood_index_code: str
    news_queries: List[str]
    prompt_index_hint: str
    has_market_stats: bool
    has_sector_rankings: bool


PK_PROFILE = MarketProfile(
    region="pk",
    mood_index_code="KSE100",
    news_queries=[
        "Pakistan Stock Exchange",
        "PSX market summary",
        "KSE-100 analysis",
        "Pakistan economy news",
        "PSX closing bell"
    ],
    prompt_index_hint="Analyze the trend of KSE100, KMI30, and other Pakistan indices",
    has_market_stats=False,
    has_sector_rankings=False,
)


def get_profile(region: str) -> MarketProfile:
    """Return the PK profile regardless of region argument"""
    return PK_PROFILE
