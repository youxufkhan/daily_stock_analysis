# Image Extract Prompt (Vision LLM)

This document records the full content of `EXTRACT_PROMPT` in `src/services/image_stock_extractor.py` to facilitate the evaluation of instruction effectiveness during PR reviews.

**When modifying EXTRACT_PROMPT**: Please update this file synchronously and show the complete changes (before/after) in the PR description so that reviewers can evaluate the optimization level for extracting code+name+confidence.

---

## Current Prompt (Full)

```
Please analyze this stock market screenshot or image, and extract all visible stock codes and names from it.

IMPORTANT: If both the stock name and code are displayed in the image (such as watchlists or ETF lists), you must extract both. Each element must contain 'code' and 'name' fields.

Output format: Return only a valid JSON array. Do not include markdown or explanations.
Each element should be an object: {"code":"Stock Code","name":"Stock Name","confidence":"high|medium|low"}
- code: Required, stock code (6 digits for A-share, 5 digits for Hong Kong stock, 1-5 letters for US stock, ETF such as 159887/512880)
- name: Required if name is present in the image (e.g., Kweichow Moutai, Bank ETF, Securities ETF), corresponding one-to-one with the code; can only be omitted if there is indeed no name in the image
- confidence: Required, recognition confidence, high=certain, medium=moderately certain, low=uncertain

Examples (when both name and code are present in the image):
- Individual stocks: 600519 Kweichow Moutai, 300750 Contemporary Amperex Technology
- HK stocks: 00700 Tencent, 09988 Alibaba
- US stocks: AAPL Apple, TSLA Tesla
- ETFs: 159887 Bank ETF, 512880 Securities ETF, 512000 Broker ETF, 512480 Semiconductor ETF, 515030 New Energy Vehicle ETF

Output Example: [{"code":"600519","name":"Kweichow Moutai","confidence":"high"},{"code":"159887","name":"Bank ETF","confidence":"high"}]

It is forbidden to return only an array of codes like ["159887","512880"]; the object format must be used. If no stock codes are found, return: []
```
