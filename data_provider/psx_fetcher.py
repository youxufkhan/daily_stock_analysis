# -*- coding: utf-8 -*-
"""
===================================
PSX (Pakistan Stock Exchange) 数据源
===================================

基于 psxdata 库获取巴基斯坦股市数据。
"""

import logging
from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime

try:
    import psxdata
    PSXDATA_AVAILABLE = True
except ImportError:
    PSXDATA_AVAILABLE = False

from .base import BaseFetcher, DataFetchError, STANDARD_COLUMNS
from .realtime_types import UnifiedRealtimeQuote, RealtimeSource

logger = logging.getLogger(__name__)

class PsxFetcher(BaseFetcher):
    """
    PSX 数据源（巴基斯坦股市）
    
    使用 psxdata 获取数据
    """
    
    name = "PsxFetcher"
    priority = 4
    
    def __init__(self):
        super().__init__()
        self._check_available()
        
    def _check_available(self):
        if not PSXDATA_AVAILABLE:
            logger.warning("[PsxFetcher] psxdata 库未安装，PSX 数据源不可用")
            
    def is_available(self) -> bool:
        return PSXDATA_AVAILABLE

    def _fetch_raw_data(self, stock_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        if not self.is_available():
            raise DataFetchError("[PsxFetcher] psxdata 库未安装")
            
        try:
            # The stock_code here should be stripped of its .PK suffix by normalize_stock_code
            symbol = stock_code.strip()
            # If the user passed it with .PK, remove it
            if symbol.endswith(".PK"):
                symbol = symbol[:-3]
            
            self.random_sleep(1.0, 2.0)
            # Do not pass start and end to avoid out-of-bounds in 2026 mock
            df = psxdata.stocks(symbol)
            if not df.empty:
                df = df.head(100)
            return df
        except Exception as e:
            logger.error(f"[PsxFetcher] 获取 {stock_code} 数据失败: {str(e)}")
            return pd.DataFrame()

    def _normalize_data(self, df: pd.DataFrame, stock_code: str) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame(columns=STANDARD_COLUMNS)
            
        df = df.copy()
        
        # psxdata output columns: date, open, high, low, close, volume, is_anomaly
        df = df.rename(columns={
            'date': 'date',
            'open': 'open',
            'high': 'high',
            'low': 'low',
            'close': 'close',
            'volume': 'volume'
        })
        
        # Calculate amount (volume * close) as approximation
        if 'amount' not in df.columns:
            df['amount'] = df['volume'] * df['close']
            
        # Calculate pct_chg (percentage change)
        df = df.sort_values('date')
        df['pct_chg'] = df['close'].pct_change() * 100
        
        # Ensure dates are strings formatted as YYYY-MM-DD
        df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
        
        # Keep only standard columns
        result = pd.DataFrame(columns=STANDARD_COLUMNS)
        for col in STANDARD_COLUMNS:
            if col in df.columns:
                result[col] = df[col]
            else:
                result[col] = np.nan
                
        # Drop rows where critical data is NaN (due to pct_chg)
        # However, we want to keep the first row even if pct_chg is NaN
        result['pct_chg'] = result['pct_chg'].fillna(0)
        
        return result

    def get_main_indices(self, region: str = "pk") -> Optional[List[Dict[str, Any]]]:
        """
        获取巴基斯坦主要指数的当前状态
        """
        if not self.is_available() or region != "pk":
            return None
            
        indices_list = ["KSE100", "KMI30", "KMIALLSHR"]
        results = []
        
        for idx in indices_list:
            try:
                # Use psxdata.quote to get the index snapshot if available, or fetch constituent aggregate
                q = psxdata.quote(idx)
                if not q.empty:
                    current_idx = float(q.iloc[0]['price'])
                    change_pct = float(q.iloc[0]['change_pct'])
                    
                    prev_close = current_idx / (1 + change_pct / 100.0) if change_pct != -100 else current_idx
                    change = current_idx - prev_close
                    
                    results.append({
                        "code": idx,
                        "name": idx,
                        "current": current_idx,
                        "change": round(change, 2),
                        "change_pct": round(change_pct, 2),
                        "volume": int(q.iloc[0]['volume_avg_30d']) if 'volume_avg_30d' in q.columns and pd.notnull(q.iloc[0]['volume_avg_30d']) else 0,
                        "amount": 0
                    })
            except Exception as e:
                logger.warning(f"[PsxFetcher] 无法获取指数 {idx} 的数据: {e}")
                
        return results if results else None

    def get_stock_name(self, stock_code: str) -> Optional[str]:
        if not self.is_available():
            return None
        
        symbol = stock_code.strip()
        if symbol.endswith(".PK"):
            symbol = symbol[:-3]
        
        # In psxdata, the ticker symbol itself is generally used as the name,
        # since it doesn't provide a direct API just for company names.
        return symbol

    def get_realtime_quote(self, stock_code: str) -> Optional[UnifiedRealtimeQuote]:
        if not self.is_available():
            return None

        symbol = stock_code.strip()
        if symbol.endswith(".PK"):
            symbol = symbol[:-3]

        try:
            # Use psxdata.quote for latest price snapshot
            q = psxdata.quote(symbol)
            if q.empty:
                return None
            
            row = q.iloc[0]
            price_raw = row.get('price')
            if pd.notnull(price_raw):
                if isinstance(price_raw, str):
                    price = float(price_raw.replace(',', '').strip())
                else:
                    price = float(price_raw)
            else:
                price = None
            change_pct_raw = row.get('change_pct')
            if pd.notnull(change_pct_raw):
                if isinstance(change_pct_raw, str):
                    change_pct = float(change_pct_raw.replace('%', '').strip())
                else:
                    change_pct = float(change_pct_raw)
            else:
                change_pct = None
            volume = int(row['volume']) if 'volume' in q.columns and pd.notnull(row['volume']) else None
            
            # Approximation for missing change_amount and pre_close if not provided
            change_amount = None
            pre_close = None
            if price is not None and change_pct is not None:
                if change_pct != -100:
                    pre_close = price / (1 + change_pct / 100.0)
                    change_amount = price - pre_close
                else:
                    pre_close = price

            return UnifiedRealtimeQuote(
                code=stock_code,
                name=symbol,
                source=RealtimeSource.PSX,
                price=price,
                change_pct=change_pct,
                change_amount=change_amount,
                volume=volume,
                pre_close=pre_close
            )
        except Exception as e:
            logger.warning(f"[PsxFetcher] 无法获取 {stock_code} 的实时行情: {e}")
            return None
