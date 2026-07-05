# -*- coding: utf-8 -*-
from __future__ import annotations

"""
===================================
股票代码与名称映射
===================================

Shared stock code -> name mapping, used by analyzer, data_provider, and name_to_code_resolver.
"""

# Stock code -> name mapping (common stocks)
STOCK_NAME_MAP = {
    # === PSX Stocks ===
    "SYS": "Systems Limited",
    "TRG": "TRG Pakistan",
    "LUCK": "Lucky Cement",
    "HUBC": "Hub Power Company",
    "ENGRO": "Engro Corporation",
    "MEBL": "Meezan Bank Limited",
    "OGDC": "Oil & Gas Development",
    "PPL": "Pakistan Petroleum",
    "FFC": "Fauji Fertilizer",
    "POL": "Pakistan Oilfields",
    "HBL": "Habib Bank Limited",
    "UBL": "United Bank Limited",
    "MCB": "MCB Bank Limited",
    "EFERT": "Engro Fertilizers",
    "PSO": "Pakistan State Oil",
}


def is_meaningful_stock_name(name: str | None, stock_code: str) -> bool:
    """Return whether a stock name is useful for display or caching."""
    if not name:
        return False

    normalized_name = str(name).strip()
    if not normalized_name:
        return False

    normalized_code = (stock_code or "").strip().upper()
    if normalized_name.upper() == normalized_code:
        return False

    if normalized_name.startswith("股票"):
        return False

    placeholder_values = {
        "N/A",
        "NA",
        "NONE",
        "NULL",
        "--",
        "-",
        "UNKNOWN",
        "TICKER",
    }
    if normalized_name.upper() in placeholder_values:
        return False

    return True
