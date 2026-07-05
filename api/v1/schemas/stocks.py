# -*- coding: utf-8 -*-
"""
===================================
Stock Data Models
===================================

Responsibilities:
1. Define real-time stock quote models
2. Define historical K-line data models
"""

from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field


class StockQuote(BaseModel):
    """Real-time Stock Quote"""
    
    stock_code: str = Field(..., description="Stock code")
    stock_name: Optional[str] = Field(None, description="Stock name")
    current_price: float = Field(..., description="Current price")
    change: Optional[float] = Field(None, description="Change amount")
    change_percent: Optional[float] = Field(None, description="Change percent (%)")
    open: Optional[float] = Field(None, description="Open price")
    high: Optional[float] = Field(None, description="High price")
    low: Optional[float] = Field(None, description="Low price")
    prev_close: Optional[float] = Field(None, description="Previous close price")
    volume: Optional[float] = Field(None, description="Trading volume (shares)")
    amount: Optional[float] = Field(None, description="Trading amount (CNY)")
    update_time: Optional[str] = Field(None, description="Update time")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "stock_code": "600519",
            "stock_name": "Kweichow Moutai",
            "current_price": 1800.00,
            "change": 15.00,
            "change_percent": 0.84,
            "open": 1785.00,
            "high": 1810.00,
            "low": 1780.00,
            "prev_close": 1785.00,
            "volume": 10000000,
            "amount": 18000000000,
            "update_time": "2024-01-01T15:00:00"
        }
    })


class KLineData(BaseModel):
    """K-line Data Point"""
    
    date: str = Field(..., description="Date")
    open: float = Field(..., description="Open price")
    high: float = Field(..., description="High price")
    low: float = Field(..., description="Low price")
    close: float = Field(..., description="Close price")
    volume: Optional[float] = Field(None, description="Trading volume")
    amount: Optional[float] = Field(None, description="Trading amount")
    change_percent: Optional[float] = Field(None, description="Change percent (%)")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "date": "2024-01-01",
            "open": 1785.00,
            "high": 1810.00,
            "low": 1780.00,
            "close": 1800.00,
            "volume": 10000000,
            "amount": 18000000000,
            "change_percent": 0.84
        }
    })


class ExtractItem(BaseModel):
    """Single extraction item (code, name, confidence)"""

    code: Optional[str] = Field(None, description="Stock code, None means parse failure")
    name: Optional[str] = Field(None, description="Stock name (if any)")
    confidence: str = Field("medium", description="Confidence level: high/medium/low")


class ExtractFromImageResponse(BaseModel):
    """Image Stock Code Extraction Response"""

    codes: List[str] = Field(..., description="Extracted stock codes (deduplicated, backward compatible)")
    items: List[ExtractItem] = Field(default_factory=list, description="Extraction details (code+name+confidence)")
    raw_text: Optional[str] = Field(None, description="Raw LLM response (for debugging)")


class StockHistoryResponse(BaseModel):
    """Historical Stock Quote Response"""
    
    stock_code: str = Field(..., description="Stock code")
    stock_name: Optional[str] = Field(None, description="Stock name")
    period: str = Field(..., description="K-line period")
    data: List[KLineData] = Field(default_factory=list, description="List of K-line data points")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "stock_code": "600519",
            "stock_name": "Kweichow Moutai",
            "period": "daily",
            "data": []
        }
    })
