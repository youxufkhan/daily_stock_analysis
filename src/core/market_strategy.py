# -*- coding: utf-8 -*-
"""Market strategy blueprints for PSX daily market recap."""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class StrategyDimension:
    """Single strategy dimension used by market recap prompts."""

    name: str
    objective: str
    checkpoints: List[str]


@dataclass(frozen=True)
class MarketStrategyBlueprint:
    """Region specific market strategy blueprint."""

    region: str
    title: str
    positioning: str
    principles: List[str]
    dimensions: List[StrategyDimension]
    action_framework: List[str]

    def to_prompt_block(self) -> str:
        """Render blueprint as prompt instructions."""
        principles_text = "\n".join([f"- {item}" for item in self.principles])
        action_text = "\n".join([f"- {item}" for item in self.action_framework])

        dims = []
        for dim in self.dimensions:
            checkpoints = "\n".join([f"  - {cp}" for cp in dim.checkpoints])
            dims.append(f"- {dim.name}: {dim.objective}\n{checkpoints}")
        dimensions_text = "\n".join(dims)

        return (
            f"## Strategy Blueprint: {self.title}\n"
            f"{self.positioning}\n\n"
            f"### Strategy Principles\n{principles_text}\n\n"
            f"### Analysis Dimensions\n{dimensions_text}\n\n"
            f"### Action Framework\n{action_text}"
        )

    def to_markdown_block(self) -> str:
        """Render blueprint as markdown section for template fallback report."""
        dims = "\n".join([f"- **{dim.name}**: {dim.objective}" for dim in self.dimensions])
        section_title = "### VI. Strategy Framework"
        return f"{section_title}\n{dims}\n"


PK_BLUEPRINT = MarketStrategyBlueprint(
    region="pk",
    title="Pakistan Market (PSX) Strategy Framework",
    positioning="Focus on KSE100 trend, volume dynamics, sector rotation, and foreign/local investment flows to form trade plans.",
    principles=[
        "Evaluate overall market direction using KSE100 and KMI30.",
        "Link conclusions to actionable portfolio adjustments.",
        "Base judgment on actual data, volume, and recent verifiable news rather than speculation."
    ],
    dimensions=[
        StrategyDimension(
            name="Trend & Structure",
            objective="Determine if the PSX is in an uptrend, consolidation, or downtrend.",
            checkpoints=["Are KSE100 and KMI30 moving together?", "Is there volume supporting the move?", "Are key support/resistance levels broken?"],
        ),
        StrategyDimension(
            name="Market Sentiment",
            objective="Identify short-term risk appetite.",
            checkpoints=["Market breadth (advancers vs decliners)", "Turnover size (in PKR)", "Is there panic selling or aggressive buying in blue chips?"],
        ),
        StrategyDimension(
            name="Sector Rotation",
            objective="Find actionable sectors and themes.",
            checkpoints=["Are energy, banking, or cement sectors driving the market?", "Are catalysts backing the leading sectors?", "Is there a spillover effect to smaller caps?"],
        ),
    ],
    action_framework=[
        "Aggressive: Index breakout + rising volume + strong sector participation. Increase exposure.",
        "Neutral: Index consolidation or low volume. Maintain current positions, trade selectively.",
        "Defensive: Index breakdown + broad selloff. Prioritize risk management and reduce exposure.",
    ],
)


def get_market_strategy_blueprint(region: str) -> MarketStrategyBlueprint:
    """Return the PK blueprint regardless of region argument."""
    return PK_BLUEPRINT
