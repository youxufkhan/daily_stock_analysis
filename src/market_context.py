# -*- coding: utf-8 -*-
"""
Market context detection for LLM prompts.

Detects the market (Pakistan Stock Exchange - PSX) from a stock code and returns
market-specific role descriptions so prompts are not hardcoded to a
single market.

Fixes: https://github.com/ZhuLinsen/daily_stock_analysis/issues/644
"""

import re
from typing import Optional


def detect_market(stock_code: Optional[str]) -> str:
    """Detect market from stock code.

    Returns:
        Always 'psx' since this is a PSX-exclusive setup.
    """
    return "psx"


# -- Market-specific role descriptions --

_MARKET_ROLES = {
    "psx": {
        "zh": "巴基斯坦股市",
        "en": "Pakistan Stock Exchange (PSX)",
    },
}

_MARKET_GUIDELINES = {
    "psx": {
        "zh": (
            "- 本次分析对象为 **巴基斯坦股市**（巴基斯坦证券交易所上市股票）。\n"
            "- 请关注 PSX 特有的交易制度、汇率波动（PKR）、政策因素及相关经济指标。"
        ),
        "en": (
            "- This analysis covers a **Pakistan Stock Exchange (PSX)** listed stock.\n"
            "- Consider PSX-specific rules, PKR exchange rate volatility, macroeconomic policy factors, and local trading mechanisms."
        ),
    },
}


def get_market_role(stock_code: Optional[str], lang: str = "zh") -> str:
    """Return market-specific role description for LLM prompt.

    Args:
        stock_code: The stock code being analyzed.
        lang: 'zh' or 'en'.

    Returns:
        Role string like 'Pakistan Stock Exchange (PSX)'.
    """
    market = detect_market(stock_code)
    lang_key = "en" if lang == "en" else "zh"
    return _MARKET_ROLES.get(market, _MARKET_ROLES["psx"])[lang_key]


def get_market_guidelines(stock_code: Optional[str], lang: str = "zh") -> str:
    """Return market-specific analysis guidelines for LLM prompt.

    Args:
        stock_code: The stock code being analyzed.
        lang: 'zh' or 'en'.

    Returns:
        Multi-line string with market-specific guidelines.
    """
    market = detect_market(stock_code)
    lang_key = "en" if lang == "en" else "zh"
    return _MARKET_GUIDELINES.get(market, _MARKET_GUIDELINES["psx"])[lang_key]
