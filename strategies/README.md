# Trading Strategies Directory

This directory stores **natural language trading strategy files** (in YAML format). The system automatically loads all `.yaml` files in this directory upon startup.

For users and documentation, we continue to refer to these capabilities as "strategies"; in code, configuration, and API fields, they are unified under the name `skill` (you can think of it as a "reusable strategy capability package").

## How to Write Custom Strategies (Strategy Skill)

Simply create a `.yaml` file and describe your trading strategy in natural language (English or any other language) — **no coding required**.

### Minimal Template

```yaml
name: my_strategy          # Unique identifier (English, lowercase with underscores)
display_name: My Strategy  # Display name
description: Short description of the strategy's purpose

instructions: |
  Your strategy description...
  Write down the evaluation criteria, entry conditions, exit conditions, etc., in natural language.
  You can reference tool names (e.g., get_daily_history, analyze_trend) to guide the AI on which data to use.
```

### Full Template

```yaml
name: my_strategy
display_name: My Strategy
description: Short description of the market scenarios the strategy applies to

# Strategy category: trend, pattern, reversal, framework
category: trend

# Core trading philosophy IDs associated with the strategy (1-7), optional
core_rules: [1, 2]

# List of tools required by the strategy, optional
# Available tools: get_daily_history, analyze_trend, get_realtime_quote,
#                  get_sector_rankings, search_stock_news, get_stock_info
required_tools:
  - get_daily_history
  - analyze_trend

# Optional aliases (used for natural language skill selection via /ask, etc.)
aliases: [my_technique, my_model]

# The following metadata is used to drive default behaviors (optional)
# default_active: whether it belongs to the default active skill set
# default_router: whether it belongs to the routing fallback skill set
# default_priority: default display/sorting priority (smaller values rank higher)
# market_regimes: market state tags that this skill preferentially adapts to
default_active: true
default_router: false
default_priority: 100
market_regimes: [trending_up]

# Detailed strategy description (natural language, supports Markdown format)
instructions: |
  **My Strategy Name**

  Evaluation Criteria:

  1. **Condition One**:
     - Check moving average alignments using `analyze_trend`.
     - Describe the trend characteristics you expect to see...

  2. **Condition Two**:
     - Describe the volume requirements...

  Score Adjustment:
  - Suggested sentiment_score adjustment when conditions are met
  - Note the strategy name in `buy_reason`
```

### Core Trading Philosophy Reference

| ID | Philosophy |
|------|------|
| 1 | Strict Entry Strategy: Only consider entry when the deviation rate is < 5% |
| 2 | Trend Trading: Bullish alignment with MA5 > MA10 > MA20 |
| 3 | Efficiency First: Volume confirms the validity of the trend |
| 4 | Buy Point Preference: Prioritize pullbacks to moving average support |
| 5 | Risk Screening: Negative news vetoes the trade |
| 6 | Price-Volume Action: Volume validates price movement |
| 7 | Strong Trend Stock Leniency: Standards can be appropriately relaxed for leading stocks |

## Custom Strategy Directory

In addition to this directory (built-in strategies), you can specify an additional custom strategy directory via environment variables:

```env
AGENT_SKILL_DIR=./my_skills
```

The system will load both built-in and custom strategies. In case of name conflicts, custom strategies override built-in ones.

The environment variable name remains `AGENT_SKILL_DIR`, which is the configuration entry point after internal unified naming; in product semantics, it still represents the "custom strategy directory".
