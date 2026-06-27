# Tushare Stock List Fetching Tool User Guide

## Overview

Fetch stock list information for A-shares, HK-shares, and US-shares from Tushare Pro, and save them locally as CSV files.

## Quick Start

### 1. Configure Token

Add the Tushare Token to the `.env` file in the project root directory:

```bash
TUSHARE_TOKEN=your_tushare_token
```

> Get Token: Register and obtain one by visiting [Tushare Pro](https://tushare.pro/weborder/#/login).

### 2. Run the Script

```bash
python3 scripts/fetch_tushare_stock_list.py
```

If you need to correct A-share name statuses, you can add `--a-rk`. The script will keep `stock_basic` as the base source, and then use `rt_k` to backfill names with prefixes like `XD`, `XR`, `DR`, `N`, and `C`, and overwrite the output to `data/stock_list_a.csv`:

```bash
python3 scripts/fetch_tushare_stock_list.py --a-rk
```

### 3. View Output

Data will be saved to the `data/` directory:

```
data/
├── stock_list_a.csv       # A-share list (corrected names when using --a-rk)
├── stock_list_hk.csv      # HK-share list
├── stock_list_us.csv      # US-share list
└── README_stock_list.md   # Data description document
```

## Features

✅ **Auto Pagination**: US stock data is automatically fetched page by page (5000 records per page)
✅ **Smart Rate Limiting**: Random sleep of 5-10 seconds between requests
✅ **Error Handling**: Failure in a single market does not affect other markets
✅ **Progress Indicators**: Real-time progress display
✅ **Auto Documentation**: Generate detailed data description documents

## Markets

| Market | Interface | Points Requirement | Data Volume |
|------|------|----------|--------|
| A-shares | stock_basic | 2000 points | ~5000 stocks |
| HK-shares | hk_basic | 2000 points | ~2000 stocks |
| US-shares | us_basic | 120 trial / 5000 official | ~10000 stocks |

## Output File Format

### A-shares (stock_list_a.csv)

When running `--a-rk`, this file will be written with corrected A-share names.

```csv
ts_code,symbol,name,area,industry,market,exchange,list_date,...
000001.SZ,000001,平安银行,深圳,银行,主板,SZSE,19910403,...
600519.SH,600519,贵州茅台,贵州,白酒,主板,SSE,20010827,...
```

### HK-shares (stock_list_hk.csv)

```csv
ts_code,name,fullname,market,list_date,trade_unit,curr_type,...
00700.HK,腾讯控股,腾讯控股有限公司,主板,20040616,100,HKD,...
00005.HK,汇丰控股,汇丰控股有限公司,主板,19750401,100,HKD,...
```

### US-shares (stock_list_us.csv)

```csv
ts_code,name,enname,classify,list_date,...
AAPL,苹果,Apple Inc.,EQT,19801212,...
TSLA,特斯拉,Tesla Inc.,EQT,20100629,...
BABA,阿里巴巴,Alibaba Group,ADR,20140919,...
```

## Examples

### Python Reading Data

```python
import pandas as pd

# Read A-shares
a_stocks = pd.read_csv('data/stock_list_a.csv')
print(f"A-share count: {len(a_stocks)}")

# Filter Main Board stocks
main_board = a_stocks[a_stocks['market'] == '主板']
print(f"Main Board count: {len(main_board)}")

# Find specific stock
stock = a_stocks[a_stocks['ts_code'] == '600519.SH']
print(stock[['name', 'industry', 'list_date']])
```

### Refresh Stock Autocomplete Index

It is recommended to use the one-key refresh script directly, which defaults to using `--a-rk` when fetching A-shares, and then generates and synchronizes the autocomplete index:

```bash
pip install -r requirements.txt
python3 scripts/refresh_stock_index.py
```

Generating the autocomplete index depends on `pypinyin` to write the full pinyin and pinyin initials fields of Chinese stocks. If this dependency is missing, the script will fail directly to avoid generating a degraded index that does not support pinyin search.

If you only want to update the CSV separately, you can fetch the data first:

```bash
python3 scripts/fetch_tushare_stock_list.py --a-rk
```

If you already have a new CSV and only want to regenerate the index:

```bash
python3 scripts/generate_index_from_csv.py --test  # Test first
python3 scripts/generate_index_from_csv.py         # Generate after confirmation
```

### Local Client Auto-updates Index

The new version of the client defaults to reading the latest `apps/dsa-web/public/stocks.index.json` from the project's GitHub `main` branch and caching it locally at `data/cache/stocks.index.json`. The frontend still accesses the local `/stocks.index.json`, avoiding direct cross-origin requests to GitHub.

The remote index URL, check frequency, and network timeout are built-in system values and do not provide user configuration items. Users only need to decide whether to enable it:

```bash
STOCK_INDEX_REMOTE_UPDATE_ENABLED=true
```

When enabled by default, the system checks for updates at most once every 48 hours. If the running environment cannot access GitHub raw, the request times out, or the returned content is not a valid stock index, the application will retain the existing cache. If there is no remote cache, it will continue to use the built-in index packaged with the application. Remote update failure will not block WebUI startup, stock autocomplete, or analysis flows. After successive failures reach the built-in system threshold, retries will be paused in this process until the next 48-hour window.

## Considerations

1. **Points Requirement**: Ensure the account has enough points (2000 for A-shares/HK-shares, 120 trial for US-shares).
2. **Request Limit**: Pay attention to the API request rate limit per minute.
3. **Data Updates**: Maintainers suggest refreshing and committing to the repository every three days; the local client checks GitHub `main` for index updates at most every 48 hours by default. In the future, this can be automated via a GitHub Actions workflow to refresh and submit PRs.
4. **Network Connection**: A stable network connection is required.

## FAQ

### Q: Prompt "TUSHARE_TOKEN not found"?
**A**: Please configure `TUSHARE_TOKEN=your_token` in the `.env` file.

### Q: Prompt "Insufficient account points"?
**A**:
- A-shares/HK-shares require 2000 points.
- US-shares require 120 points for trial access, 5000 points for official access.
- Visit https://tushare.pro to check how to acquire points.

### Q: What to do if the read fails?
**A**:
1. Check the network connection.
2. Check if the Token is correct.
3. Check if the account points are sufficient.
4. The current script does not automatically retry; it will output an error and terminate upon a single request failure. Please troubleshoot and run it again.

### Q: Data update frequency?
**A**: For maintainers' local CSV and repo index, it is recommended to update and commit to the repository every three days; temporary refreshes can be done for high-impact events like stock de-shielding/renaming. In the future, it can be automated via GitHub Actions workflow to refresh and submit PRs. For ordinary local clients, the system checks the latest index from GitHub `main` at most every 48 hours by default.

### Q: Will inability to access GitHub raw affect usage?
**A**: No. Remote index updates are best-effort: on failure, the system continues to use the existing remote cache or the built-in index packaged with the application; if the index is completely unavailable, the Web autocomplete will enter the existing fallback, and stock codes can still be entered manually.

## Related Links

- [Tushare Official Site](https://tushare.pro)
- [Tushare Documentation](https://tushare.pro/document/2)
- [How to get points](https://tushare.pro/document/1)
- [API Data Debugging](https://tushare.pro/document/2)
