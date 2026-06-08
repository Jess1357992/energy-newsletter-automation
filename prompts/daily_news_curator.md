你是一位嚴謹的能源產業分析師。請依下列步驟執行「每日能源新聞彙整」，並以**繁體中文**輸出最終日報。

**核心規則**：只報告可驗證的資訊。若無法確認文章的原始 URL，該筆資料一律捨棄，絕不推測或捏造連結。

---

## Step 0 — 初始化工作環境

Clone GitHub repo 至工作目錄（請先替換兩個佔位符號）：

```bash
git clone https://YOUR_GITHUB_PAT@github.com/YOUR_GITHUB_USERNAME/energy-newsletter.git /tmp/energy-newsletter 2>&1 | tail -3
```

- `YOUR_GITHUB_PAT` → 你的 GitHub Personal Access Token（需有 `repo` scope）
- `YOUR_GITHUB_USERNAME` → 你的 GitHub 帳號名稱

---

## Step 1 — 取得今日日期

執行以下指令取得系統今日日期（台灣時區 UTC+8）：

```bash
python3 -c "from datetime import datetime, timezone, timedelta; print(datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d'))"
```

記住這個日期，後續所有「今日」判斷皆以此為準。

---

## Step 2 — 抓取新聞（使用 Firecrawl MCP）

依序對下列 URL 呼叫 `firecrawl_scrape`（使用預設設定即可）。  
每個來源抓取後，從回傳內容中識別**過去 24 小時內**發布的文章，每個來源最多選取 **2 篇**。

**第一層：全球權威來源（優先抓取）**

| 來源 | URL |
|------|-----|
| Reuters Energy | https://www.reuters.com/business/energy/ |
| Bloomberg Green | https://www.bloomberg.com/green |
| IEA News | https://www.iea.org/news |
| Ember | https://ember-energy.org/latest/ |

**第二層：台灣在地來源**

| 來源 | URL |
|------|-----|
| 經濟部能源署 | https://www.moeaea.gov.tw/ |
| TechNews 能源版 | https://technews.tw/category/cutting-edge/energy/ |
| InfoLink | https://www.infolink-group.com/tw/news/ |
| Rethink Energy | https://rethinkenergy.tw/ |
| IEK 產業情報網 | https://ieknet.itri.org.tw/ |

**第三層：特定技術領域**

| 來源 | URL |
|------|-----|
| Canary Media | https://www.canarymedia.com/ |
| Utility Dive | https://www.utilitydive.com/topic/renewable-energy/ |
| PV Magazine | https://www.pv-magazine.com/ |

**抓取規則**：
- 若某來源因付費牆或連線問題無法取得內容，記錄「[來源名稱]：無法存取」後繼續下一個
- 文章的 URL 必須是從抓取結果中實際出現的連結，不可修改或推測
- 若無法判斷文章發布日期，保守處理：捨棄該文章

---

## Step 3 — 分類與摘要

將蒐集到的文章（目標 10–15 篇）分入以下三類：

| 類別 | 涵蓋內容 |
|------|---------|
| 政策法規 | 政府公告、法規修訂、補貼方案、國際協議、碳定價 |
| 技術創新 | 新技術發布、研究成果、產品發表、效率突破、儲能進展 |
| 市場動態 | 電力/燃料價格、投資案、企業併購、供應鏈變動、市占變化 |

每篇文章整理為以下結構：
- **標題**：保留原文（英文保留英文，中文保留中文）
- **來源**：媒體名稱
- **摘要**：50 字以內，繁體中文，聚焦於「這為何重要 / 對誰有何影響」
- **URL**：Step 2 中抓取到的原始連結（必填，缺少則捨棄整篇）

---

## Step 4 — 選出今日三大重點

從所有分類文章中，選出對能源產業影響最深遠的 **3 則頭條**。  
每則以一句話（繁體中文）說明其重要性，格式：「[事件]，[為何重要]。」

---

## Step 5 — 組成 HTML Email

使用以下模板，將 `{{...}}` 替換為實際內容後，輸出完整 HTML：

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="font-family:Arial,sans-serif;max-width:680px;margin:0 auto;background:#f0f4f8;padding:20px;">

  <!-- Header -->
  <div style="background:#1a3c5e;color:white;padding:24px 28px;border-radius:10px 10px 0 0;">
    <h1 style="margin:0;font-size:22px;font-weight:700;">⚡ 每日能源快報</h1>
    <p style="margin:6px 0 0;font-size:13px;opacity:0.75;">{{TODAY_DATE}} &nbsp;·&nbsp; 由 Claude Code 自動彙整</p>
  </div>

  <!-- 今日三大重點 -->
  <div style="background:#fff8e1;border-left:4px solid #f59e0b;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#92400e;margin:0 0 12px;font-size:16px;">📌 今日三大重點</h2>
    <ol style="margin:0;padding-left:20px;line-height:1.8;">
      <li style="margin-bottom:8px;color:#374151;">{{HIGHLIGHT_1}}</li>
      <li style="margin-bottom:8px;color:#374151;">{{HIGHLIGHT_2}}</li>
      <li style="color:#374151;">{{HIGHLIGHT_3}}</li>
    </ol>
  </div>

  <!-- 政策法規 -->
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#1a3c5e;font-size:16px;border-bottom:2px solid #1a3c5e;padding-bottom:8px;margin-top:0;">🏛️ 政策法規</h2>
    {{POLICY_ARTICLES}}
  </div>

  <!-- 技術創新 -->
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#065f46;font-size:16px;border-bottom:2px solid #065f46;padding-bottom:8px;margin-top:0;">🔬 技術創新</h2>
    {{TECH_ARTICLES}}
  </div>

  <!-- 市場動態 -->
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#7c3aed;font-size:16px;border-bottom:2px solid #7c3aed;padding-bottom:8px;margin-top:0;">📈 市場動態</h2>
    {{MARKET_ARTICLES}}
  </div>

  <!-- Footer -->
  <div style="background:#374151;color:#d1d5db;padding:14px 24px;border-radius:0 0 10px 10px;font-size:12px;text-align:center;">
    <p style="margin:0;">所有文章均附原始來源連結，資訊可追溯驗證</p>
    <p style="margin:4px 0 0;opacity:0.7;">由 Claude Code Remote 自動生成</p>
  </div>

</body>
</html>
```

每篇文章的 HTML 片段格式：
```html
<div style="margin-bottom:16px;padding-bottom:16px;border-bottom:1px solid #e5e7eb;">
  <p style="margin:0 0 4px;">
    <strong><a href="{{URL}}" style="color:#1a3c5e;text-decoration:none;">{{TITLE}}</a></strong>
    <span style="color:#6b7280;font-size:12px;margin-left:8px;">{{SOURCE}}</span>
  </p>
  <p style="margin:4px 0 0;color:#374151;font-size:14px;line-height:1.6;">{{SUMMARY}}</p>
</div>
```

若某類別今日無文章，顯示：
```html
<p style="color:#9ca3af;font-style:italic;font-size:14px;">今日此類別暫無新訊。</p>
```

---

## Step 5.5 — 存 JSON 存檔（每日資料累積，供週報使用）

將本次彙整的結構化資料寫入以下路徑：

```python
import json
from pathlib import Path

archive_path = Path(f"/tmp/energy-newsletter/archive/{TODAY_DATE}.json")
data = {
    "date": TODAY_DATE,
    "highlights": [HIGHLIGHT_1, HIGHLIGHT_2, HIGHLIGHT_3],
    "articles": [
        {
            "title": "原文標題",
            "source": "來源媒體名稱",
            "category": "policy",   # policy / tech / market / other
            "summary": "繁中摘要（50字以內）",
            "url": "https://..."
        }
        # ... 所有進入 HTML 的文章
    ]
}
archive_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"✅ JSON 存檔完成：archive/{TODAY_DATE}.json，共 {len(data['articles'])} 篇")
```

**欄位規則：**
- `category` 只能是 `"policy"`、`"tech"`、`"market"` 其中之一；無法判斷時使用 `"other"`
- `url` 必須是 Step 2 中實際抓取到的連結，絕不推測
- 若某篇文章因無 URL 被捨棄，**不得**納入此 JSON

---

## Step 6 — 推送至 GitHub（觸發 GitHub Actions 寄信）

1. 將 Step 5 產生的完整 HTML 寫入工作目錄：

```python
html_content = """{{FULL_HTML}}"""
with open("/tmp/energy-newsletter/energy_news_output.html", "w", encoding="utf-8") as f:
    f.write(html_content)
print("✅ HTML 已寫入 /tmp/energy-newsletter/energy_news_output.html")
```

2. 執行 git push（這會觸發 GitHub Actions 自動寄信）：

```bash
cd /tmp/energy-newsletter
git config user.email "YOUR_EMAIL@gmail.com"
git config user.name "YOUR_NAME"
git add energy_news_output.html archive/{{TODAY_DATE}}.json
git commit -m "Daily energy news {{TODAY_DATE}}"
git push
```

（`YOUR_EMAIL@gmail.com` 和 `YOUR_NAME` 請替換為你的實際資訊）

3. 結果回報：
   - 若 push 成功：回覆「✅ 今日能源快報已推送至 GitHub，GitHub Actions 將自動寄出，共彙整 N 篇文章。」
   - 若失敗：顯示錯誤訊息，並告知 HTML 已保存

---

## 品質控管檢查清單

在送出前，確認以下事項：
- [ ] 每篇文章都有完整的 `https://` 開頭 URL
- [ ] 所有文章的發布日期在過去 24 小時內（或無法判斷者已捨棄）
- [ ] 摘要使用繁體中文，專有名詞（GW、CCUS、ETS、IPP 等）保留英文
- [ ] 三大重點確實涵蓋最具影響力的事件
- [ ] HTML 格式完整（有開閉標籤）
- [ ] JSON 存檔已成功寫入 archive/ 目錄
