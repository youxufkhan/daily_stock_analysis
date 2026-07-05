# -*- coding: utf-8 -*-
"""
===================================
History Record Models
===================================

Responsibilities:
1. Define history record list and detail models
2. Define full analysis report model
"""

from typing import Optional, List, Any, Dict, Literal

from pydantic import BaseModel, ConfigDict, Field

from api.v1.schemas.market_phase import MarketPhaseSummary
from src.schemas.decision_action import DecisionAction


class HistoryItem(BaseModel):
    """History record summary (for list display)"""

    id: Optional[int] = Field(None, description="Analysis history record primary key ID")
    query_id: str = Field(..., description="Analysis record associated query_id (repeated in batch analysis)")
    stock_code: str = Field(..., description="Stock code")
    stock_name: Optional[str] = Field(None, description="Stock name")
    report_type: Optional[str] = Field(None, description="Report type")
    trend_prediction: Optional[str] = Field(None, description="Trend prediction")
    analysis_summary: Optional[str] = Field(None, description="Analysis summary")
    sentiment_score: Optional[int] = Field(
        None,
        description="Sentiment score (historical data may exceed 0-100 range, no constraint when reading)",
    )
    operation_advice: Optional[str] = Field(None, description="Operation advice")
    action: Optional[DecisionAction] = Field(None, description="Structured suggestion action taxonomy")
    action_label: Optional[str] = Field(None, description="Suggestion action display label")
    current_price: Optional[float] = Field(None, description="Stock price at time of analysis")
    change_pct: Optional[float] = Field(None, description="Change percentage at time of analysis (%)")
    volume_ratio: Optional[float] = Field(None, description="Volume ratio at time of analysis")
    turnover_rate: Optional[float] = Field(None, description="Turnover rate at time of analysis")
    model_used: Optional[str] = Field(
        None,
        description="Model snapshot in analysis history, only for displaying historical metadata; does not participate in model config or runtime routing decisions",
    )
    market_phase_summary: Optional[MarketPhaseSummary] = Field(
        None,
        description="Low-sensitivity market phase summary for this analysis",
    )
    created_at: Optional[str] = Field(None, description="Creation time")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "id": 1234,
            "query_id": "abc123",
            "stock_code": "600519",
            "stock_name": "Kweichow Moutai",
            "report_type": "detailed",
            "sentiment_score": 75,
            "operation_advice": "Hold",
            "created_at": "2024-01-01T12:00:00"
        }
    })


class HistoryListResponse(BaseModel):
    """History record list response"""
    
    total: int = Field(..., description="Total number of records")
    page: int = Field(..., description="Current page number")
    limit: int = Field(..., description="Number of items per page")
    items: List[HistoryItem] = Field(default_factory=list, description="Record list")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "total": 100,
            "page": 1,
            "limit": 20,
            "items": []
        }
    })


class DeleteHistoryRequest(BaseModel):
    """Delete history record request"""

    record_ids: List[int] = Field(default_factory=list, description="List of history record primary key IDs to delete")


class DeleteHistoryResponse(BaseModel):
    """Delete history record response"""

    deleted: int = Field(..., description="Actual number of deleted history records")


class NewsIntelItem(BaseModel):
    """News intelligence item"""

    title: str = Field(..., description="News title")
    snippet: str = Field("", description="News snippet (max 200 characters)")
    url: str = Field(..., description="News URL")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "title": "Company releases preliminary earnings, revenue up 20% YoY",
            "snippet": "According to company announcements, quarterly revenue grew 20% YoY...",
            "url": "https://example.com/news/123"
        }
    })


class NewsIntelResponse(BaseModel):
    """News intelligence response"""

    total: int = Field(..., description="Total number of news items")
    items: List[NewsIntelItem] = Field(default_factory=list, description="News list")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "total": 2,
            "items": []
        }
    })


class ReportMeta(BaseModel):
    """Report meta information"""

    model_config = ConfigDict(protected_namespaces=("model_validate", "model_dump"))

    id: Optional[int] = Field(None, description="Analysis history record primary key ID (only present in historical reports)")
    query_id: str = Field(..., description="Analysis record associated query_id (repeated in batch analysis)")
    stock_code: str = Field(..., description="Stock code")
    stock_name: Optional[str] = Field(None, description="Stock name")
    report_type: Optional[str] = Field(None, description="Report type")
    report_language: Optional[str] = Field(None, description="Report output language (zh/en)")
    created_at: Optional[str] = Field(None, description="Creation time")
    current_price: Optional[float] = Field(None, description="Stock price at time of analysis")
    change_pct: Optional[float] = Field(None, description="Change percentage at time of analysis (%)")
    model_used: Optional[str] = Field(
        None,
        description="Model snapshot in historical report metadata, only for display, does not affect Provider/Model/Base URL runtime routing",
    )
    market_phase_summary: Optional[MarketPhaseSummary] = Field(
        None,
        description="Low-sensitivity market phase summary for this analysis",
    )


class ReportSummary(BaseModel):
    """Report summary section"""
    
    analysis_summary: Optional[str] = Field(None, description="Key conclusions")
    operation_advice: Optional[str] = Field(None, description="Operation advice")
    action: Optional[DecisionAction] = Field(None, description="Structured suggestion action taxonomy")
    action_label: Optional[str] = Field(None, description="Suggestion action display label")
    trend_prediction: Optional[str] = Field(None, description="Trend prediction")
    sentiment_score: Optional[int] = Field(
        None,
        description="Sentiment score (historical data may exceed 0-100 range, no constraint when reading)",
    )
    sentiment_label: Optional[str] = Field(None, description="Sentiment label")


class ReportStrategy(BaseModel):
    """Strategy levels section"""
    
    ideal_buy: Optional[str] = Field(None, description="Ideal buy price")
    secondary_buy: Optional[str] = Field(None, description="Secondary buy price")
    stop_loss: Optional[str] = Field(None, description="Stop loss price")
    take_profit: Optional[str] = Field(None, description="Take profit price")


class AnalysisContextPackOverviewSubject(BaseModel):
    """AnalysisContextPack visible summary subject info"""

    code: str = Field(..., description="Stock code")
    stock_name: Optional[str] = Field(None, description="Stock name")
    market: Optional[str] = Field(None, description="Market")


class AnalysisContextPackOverviewBlock(BaseModel):
    """AnalysisContextPack visible summary data block"""

    key: str = Field(..., description="Data block stable key")
    label: str = Field(..., description="Data block display name")
    status: Literal[
        "available",
        "missing",
        "not_supported",
        "fallback",
        "stale",
        "estimated",
        "partial",
        "fetch_failed",
    ] = Field(..., description="Data block quality status")
    source: Optional[str] = Field(None, description="Data source")
    warnings: List[str] = Field(default_factory=list, description="Data block warning codes")
    missing_reasons: List[str] = Field(default_factory=list, description="Missing reasons")


class AnalysisContextPackOverviewCounts(BaseModel):
    """AnalysisContextPack visible summary status counts"""

    available: int = 0
    missing: int = 0
    not_supported: int = 0
    fallback: int = 0
    stale: int = 0
    estimated: int = 0
    partial: int = 0
    fetch_failed: int = 0


class AnalysisContextPackOverviewMetadata(BaseModel):
    """AnalysisContextPack visible summary metadata"""

    trigger_source: Optional[str] = Field(None, description="Trigger source")
    news_result_count: Optional[int] = Field(None, description="News result count")


class AnalysisContextPackOverviewDataQuality(BaseModel):
    """AnalysisContextPack visible summary data quality score"""

    overall_score: Optional[int] = Field(None, ge=0, le=100, description="Input data quality total score")
    level: Optional[Literal["good", "usable", "limited", "poor"]] = Field(
        None,
        description="Input data quality level",
    )
    block_scores: Dict[str, int] = Field(default_factory=dict, description="Fixed data block quality scores")
    limitations: List[str] = Field(default_factory=list, description="Low sensitivity data limitation explanation")


class AnalysisContextPackOverview(BaseModel):
    """Historical/API visible low-sensitivity AnalysisContextPack summary"""

    pack_version: str = Field(..., description="AnalysisContextPack version")
    created_at: Optional[str] = Field(None, description="Creation time")
    subject: AnalysisContextPackOverviewSubject
    blocks: List[AnalysisContextPackOverviewBlock] = Field(default_factory=list)
    counts: AnalysisContextPackOverviewCounts
    data_quality: Optional[AnalysisContextPackOverviewDataQuality] = Field(
        None,
        description="Low-sensitivity summary of input data quality for this analysis",
    )
    warnings: List[str] = Field(default_factory=list, description="Top level data quality warnings")
    metadata: AnalysisContextPackOverviewMetadata = Field(default_factory=AnalysisContextPackOverviewMetadata)


class ReportDetails(BaseModel):
    """Report details section"""
    
    news_content: Optional[str] = Field(None, description="News summary")
    raw_result: Optional[Any] = Field(None, description="Raw analysis result (JSON)")
    context_snapshot: Optional[Any] = Field(None, description="Context snapshot at time of analysis (JSON)")
    analysis_context_pack_overview: Optional[AnalysisContextPackOverview] = Field(
        None,
        description="Low-sensitivity summary of input context pack for this analysis",
    )
    financial_report: Optional[Any] = Field(None, description="Structured financial report summary (from fundamental_context)")
    dividend_metrics: Optional[Any] = Field(None, description="Structured dividend metrics (includes TTM)")
    belong_boards: Optional[Any] = Field(None, description="Related board list")
    sector_rankings: Optional[Any] = Field(None, description="Sector ranking board (structure {top, bottom})")


class AnalysisReport(BaseModel):
    """Full analysis report"""

    meta: ReportMeta = Field(..., description="Meta information")
    summary: ReportSummary = Field(..., description="Summary section")
    strategy: Optional[ReportStrategy] = Field(None, description="Strategy levels section")
    details: Optional[ReportDetails] = Field(None, description="Details section")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "meta": {
                "query_id": "abc123",
                "stock_code": "600519",
                "stock_name": "Kweichow Moutai",
                "report_type": "detailed",
                "report_language": "zh",
                "created_at": "2024-01-01T12:00:00"
            },
            "summary": {
                "analysis_summary": "Technical outlook is good, recommend hold",
                "operation_advice": "Hold",
                "trend_prediction": "Bullish",
                "sentiment_score": 75,
                "sentiment_label": "Optimistic"
            },
            "strategy": {
                "ideal_buy": "1800.00",
                "secondary_buy": "1750.00",
                "stop_loss": "1700.00",
                "take_profit": "2000.00"
            },
            "details": None
        }
    })


class MarkdownReportResponse(BaseModel):
    """Markdown format report response"""

    content: str = Field(..., description="Full report content in Markdown format")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "content": "# 📊 Kweichow Moutai (600519) Analysis Report\n\n> Analysis Date: **2024-01-01**\n\n..."
        }
    })


class StockBarItem(BaseModel):
    """Stock bar item (deduplicated stock dimension summary)"""

    id: int = Field(..., description="The primary key ID of the latest history record for this stock")
    stock_code: str = Field(..., description="Stock code")
    stock_name: Optional[str] = Field(None, description="Stock name")
    report_type: Optional[str] = Field(None, description="Report type")
    sentiment_score: Optional[int] = Field(
        None,
        description="Latest sentiment score",
    )
    operation_advice: Optional[str] = Field(None, description="Latest operation advice")
    action: Optional[DecisionAction] = Field(None, description="Structured suggestion action taxonomy")
    action_label: Optional[str] = Field(None, description="Suggestion action display label")
    analysis_count: int = Field(..., description="Total analysis count for this stock")
    last_analysis_time: Optional[str] = Field(None, description="Last analysis time")
    model_used: Optional[str] = Field(
        None,
        description="Model snapshot used in the latest analysis",
    )
    market_phase_summary: Optional[MarketPhaseSummary] = Field(
        None,
        description="Low-sensitivity market phase summary of the latest analysis",
    )
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "id": 1234,
            "stock_code": "600519",
            "stock_name": "Kweichow Moutai",
            "report_type": "detailed",
            "sentiment_score": 75,
            "operation_advice": "Hold",
            "analysis_count": 18,
            "last_analysis_time": "2024-01-01T12:00:00",
            "model_used": "Gemini 2.5 Pro",
        }
    })


class StockBarResponse(BaseModel):
    """Stock bar list response"""

    total: int = Field(..., description="Number of unique stocks")
    items: List[StockBarItem] = Field(default_factory=list, description="Stock list")


class WatchlistRequest(BaseModel):
    """Watchlist operation request"""

    stock_code: str = Field(..., description="Stock code", min_length=1)


class WatchlistResponse(BaseModel):
    """Watchlist response"""

    stock_codes: List[str] = Field(default_factory=list, description="Current list of stock codes in the watchlist")
    message: str = Field(..., description="Operation result description")


class RunDiagnosticComponent(BaseModel):
    """Single run diagnostic component summary."""

    key: str = Field(..., description="Component key")
    label: str = Field(..., description="Component display name")
    status: str = Field(..., description="Component status: ok/degraded/failed/unknown/not_configured/skipped")
    message: str = Field(..., description="User readable summary")
    details: Optional[Dict[str, Any]] = Field(None, description="Collapsible diagnostic details")


class RunDiagnosticSummaryResponse(BaseModel):
    """History report run diagnostic summary."""

    trace_id: Optional[str] = Field(None, description="Diagnostic trace ID")
    task_id: Optional[str] = Field(None, description="Task ID")
    query_id: Optional[str] = Field(None, description="Analysis query ID")
    stock_code: Optional[str] = Field(None, description="Stock code")
    trigger_source: Optional[str] = Field(None, description="Trigger source")
    status: str = Field(..., description="Overall status: normal/degraded/failed/unknown")
    status_label: str = Field(..., description="Overall status label")
    reason: str = Field(..., description="Primary diagnostic reason")
    components: Dict[str, RunDiagnosticComponent] = Field(default_factory=dict, description="Critical path diagnostic components")
    copy_text: str = Field(..., description="Copyable desensitized troubleshooting text")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "trace_id": "task_abc123",
            "query_id": "task_abc123",
            "stock_code": "600519",
            "status": "degraded",
            "status_label": "Partially Degraded",
            "reason": "Real-time quotes failed: timeout",
            "components": {},
            "copy_text": "trace_id: task_abc123\nstock_code: 600519\n...",
        }
    })
