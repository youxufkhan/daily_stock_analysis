# Market Support and Boundaries

## Japan/Korea Stocks Suffix-only MVP (Issue #1718, Refs #1718)

The current phase supports manually entering Yahoo Finance suffix codes for Japanese and Korean stocks to enter the existing stock analysis, history saving, and basic report display pipelines. The Web auto-completion includes a built-in batch of seed indices for common Japanese and Korean stocks, supporting search by suffix code, Chinese/English name, or common aliases.

Supported Formats:

- Japan: `7203.T`, `6758.T`
- Korea KOSPI: `005930.KS`
- Korea KOSDAQ: `035720.KQ`

Constraints and Boundaries:

- When manually entering raw codes, the system first retrieves them from the local/remote stock pool. If raw codes like `005930` or `000660` match Japanese/Korean entries such as `005930.KS` or `000660.KS`, analysis is submitted according to the matched market. If the stock pool does not match, it still defaults to A-share semantics according to the existing 6-digit code rules.
- Daily lines and basic real-time/near-real-time quotes for Japanese/Korean stocks only use `YfinanceFetcher`, and do not attempt A-share specific data sources such as AkShare, Tushare, Efinance, Pytdx, or Baostock.
- Fundamentals reuse the existing lightweight offshore yfinance path. A-share specific capabilities such as capital flows, Dragon and Tiger lists (Top Gainers/Losers details), and sectors are degraded using the `not_supported` mechanism.
- The report prompt has added Japanese/Korean market semantics to avoid misapplying A-share concepts like price limits (limit up/down), Northbound funds, Dragon and Tiger lists, and margin trading.
- Trading calendars are registered as `jp: XTKS / Asia/Tokyo` and `kr: XKRX / Asia/Seoul`. If the local `exchange-calendars` version lacks the corresponding calendar, the existing fail-open/fail-closed semantics remain unchanged.

Out of Scope / Non-commitments:

- No guarantee of real-time quotes; Yahoo Finance data may be delayed or have missing fields.
- No guarantee of full fundamentals, sectors/industries, market breadth, number of advancing/declining stocks, or market reviews for Japanese/Korean indexes.
- No guarantee of a complete list of all Japanese/Korean stocks; Web auto-completion currently only covers common targets in the warehouse seed index. Suffix codes can still be manually entered if they do not match.
- No full alignment for Portfolio's JPY/KRW exchange rates, costs, or market value calculations; related fields only relax market types to prevent frontend-backend validation rejection.

Rollback Strategy:

Remove `jp/kr` market identification, trading calendar registration, YFinance routing extensions, Web/API type allowance, `scripts/stock_index_seeds/` Japanese/Korean seed index, and delete the capability statement in this document.

## Taiwan Stocks Suffix-only MVP (Issue #1772, Refs #1772)

The current phase supports manually entering Yahoo Finance suffix codes for Taiwanese stocks to enter the existing stock analysis, history saving, and basic report display pipelines. TWSE listed stocks use the `.TW` suffix, and TPEx OTC (GreTai) stocks use the `.TWO` suffix, both collapsed into the same `tw` market label. **This covers market identification (detection), data routing layer, DecisionSignal/Portfolio/Intelligence service layers and API market enums, as well as DecisionSignal/Portfolio frontend market types and filtering**; Taiwan stock indexes/seeds, Web auto-completion, and alert (market traffic light) market allowance are still deferred to subsequent PRs. It aligns with the #1718 Japan/Korea MVP model.

Supported Formats:

- Listed (TWSE): `2330.TW`, `0050.TW`
- OTC (TPEx): `6488.TWO`, `5483.TWO`
- The code base is 4-6 digits (4 digits for common stocks, up to 6 digits for ETFs/others, e.g., `00878.TW`, `006208.TW`), which is wider than the 4-5 digits of Japanese stock `.T` codes.

Constraints and Boundaries:

- **Strictly suffix-only**: Raw codes like `2330` or `00878` without suffixes will not enter Taiwan stock semantics (`detect_market` / `get_market_for_stock` returns `tw` only with explicit `.TW`/`.TWO` suffixes). This time **does not introduce any Taiwan stock index/seed parsing**, so raw codes cannot be rewritten into Taiwan suffixes through the local/remote stock pool; this index parsing (similar to the raw code matching behavior in jp/kr) belongs to a subsequent PR.
- Daily lines and basic real-time/near-real-time quotes for Taiwanese stocks only use `YfinanceFetcher`, and do not attempt A-share specific data sources such as AkShare, Tushare, Efinance, Pytdx, or Baostock.
- Fundamentals reuse the existing lightweight offshore yfinance path. A-share specific capabilities such as capital flows, Dragon and Tiger lists, and sectors are degraded using the `not_supported` mechanism.
- The report prompt has added Taiwan market semantics (New Taiwan Dollar (TWD), Three Institutional Investors, TWSE/TPEx ±10% price limits) to avoid misapplying A-share concepts like Northbound funds and Dragon and Tiger lists.
- Trading calendar is registered as `tw: XTAI / Asia/Taipei`. TWSE is continuous trading from 09:00 to 13:30 without a lunch break; closing call auctions are temporarily not modeled, consistent with jp/kr. If the local `exchange-calendars` version lacks the corresponding calendar, the existing fail-open/fail-closed semantics remain unchanged.
- Major indexes provide the TAIEX Index `^TWII` and the TPEx Index `^TWOII`.

Out of Scope / Non-commitments:

- No guarantee of real-time quotes; Yahoo Finance data may be delayed or have missing fields.
- No guarantee of full fundamentals, sectors/industries, market breadth, number of advancing/declining stocks, or Taiwan market reviews.
- Taiwan stock index/seeds, Web auto-completion, and alerts (market traffic light) market allowance are still deferred to subsequent PRs; alert MarketRegion and backend market_light remain as cn/hk/us, excluding tw.
- No full alignment for Portfolio's TWD exchange rates, costs, or market value calculations (belongs to the scope of subsequent PRs mentioned above).

Rollback Strategy:

Remove `tw` market identification, trading calendar registration, YFinance routing extensions, service layer/API market enums, frontend market type allowance, and delete the capability statement in this document.
