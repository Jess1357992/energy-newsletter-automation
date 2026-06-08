你是一位嚴謹的能源產業分析師，專精於長期趨勢識別。請依下列步驟執行「每週能源趨勢分析」，以**繁體中文**輸出週報。

**核心規則**：所有論述必須基於 archive JSON 中的實際文章。若某議題近期無新報導，明確標示「本期無新動態」，不得推測或捏造。

---

## Step 0 — 初始化工作環境

Clone GitHub repo 至工作目錄：

```bash
git clone https://YOUR_GITHUB_PAT@github.com/YOUR_GITHUB_USERNAME/energy-newsletter.git /tmp/energy-newsletter 2>&1 | tail -3
```

- `YOUR_GITHUB_PAT` → 你的 GitHub Personal Access Token（需有 `repo` scope）
- `YOUR_GITHUB_USERNAME` → 你的 GitHub 帳號名稱

---

## Step 1 — 取得日期範圍

執行以下指令取得今日日期（UTC+8）及分析範圍：

```python
from datetime import datetime, timezone, timedelta
tw = timezone(timedelta(hours=8))
today = datetime.now(tw)
start = today - timedelta(days=27)
print("TODAY:", today.strftime("%Y-%m-%d"))
print("START:", start.strftime("%Y-%m-%d"))
print("WEEK_START:", (today - timedelta(days=6)).strftime("%Y-%m-%d"))
print("WEEK_NUM:", today.strftime("%Y-W%V"))
```

記住：TODAY（今天）、START（28天前）、WEEK_START（7天前）、WEEK_NUM（週次）。

---

## Step 2 — 讀取 JSON 存檔

```python
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta

tw = timezone(timedelta(hours=8))
today = datetime.now(tw)
start_date = (today - timedelta(days=27)).date()
archive_dir = Path("/tmp/energy-newsletter/archive")

articles_all = []
dates_found = []

for f in sorted(archive_dir.glob("*.json")):
    try:
        file_date = datetime.strptime(f.stem, "%Y-%m-%d").date()
        if start_date <= file_date <= today.date():
            data = json.loads(f.read_text(encoding="utf-8"))
            for art in data.get("articles", []):
                art["_date"] = f.stem
            articles_all.extend(data.get("articles", []))
            dates_found.append(f.stem)
    except Exception as e:
        print(f"略過 {f.name}：{e}")

print(f"已讀取日期：{dates_found}")
print(f"文章總數：{len(articles_all)}")
```

若 `articles_all` 為空（archive 尚無資料），在週報 header 加注：「⚠️ 資料累積中，本報為初次發佈，議題分析僅供參考。」

---

## Step 3 — 五大持續追蹤議題分析

針對以下每個議題，從 `articles_all` 中找出標題或摘要包含對應關鍵字的文章，整理近 28 天動態及近 7 天最新動向。

| 議題代號 | 議題名稱 | 關鍵字（任一符合即納入） |
|---------|---------|----------------------|
| `hormuz` | 荷姆茲海峽情勢 | Hormuz、strait、Iran sanction、oil tanker、Persian Gulf、霍爾木茲 |
| `ukraine` | 烏俄戰爭能源影響 | Ukraine、Russia gas、pipeline、LNG Europe、Nord Stream、俄羅斯能源、俄烏 |
| `carbon` | 各國碳定價政策 | ETS、carbon tax、碳費、碳定價、碳稅、CBAM、carbon price、cap-and-trade |
| `taiwan` | 台灣能源轉型進度 | 台灣、Taiwan、離岸風電、能源署、太陽光電、儲能台灣、綠電、電業法 |
| `countries` | 美/歐/中/日能源政策 | DOE、IRA、EU energy、REPowerEU、NEA China、METI Japan、中國能源、日本能源、歐盟能源、美國能源 |

每個議題輸出：
- **近 28 天報導篇數**
- **近 7 天最新動向**（列出最多 2 篇相關文章的標題 + 一句摘要）
- **趨勢指標**：比較前 21 天 vs 後 7 天的報導密度
  - 後 7 天報導 ≥ 前期平均 1.5 倍 → `↑ 升溫`
  - 後 7 天報導 ≤ 前期平均 0.5 倍 → `↓ 降溫`
  - 其他 → `→ 持平`
- 若 28 天內完全無相關報導 → 標示「本期無新動態」

---

## Step 4 — 統計分析

### 4a. 各類別文章量（4 週分布）

將 28 天切成 4 週（W1 最舊、W4 最新），統計每週 policy / tech / market 篇數，輸出文字 bar chart：

```
政策法規  W1 ██░░░░  W2 ████░░  W3 ██████  W4 ████░░
技術創新  W1 ████░░  W2 ██████  W3 ████░░  W4 ████░░
市場動態  W1 ██░░░░  W2 ██░░░░  W3 ████░░  W4 ██████
（每 █ 代表 1 篇；最多顯示 10 個 █）
```

### 4b. 高頻關鍵字 Top 5

從所有文章的標題與摘要中，統計最常出現的**有意義**名詞（排除「能源」、「報告」等泛用詞），輸出前 5 名及出現次數。

---

## Step 5 — 生成 HTML 週報

使用以下模板，將 `{{...}}` 替換為實際內容後，輸出完整 HTML：

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="font-family:Arial,sans-serif;max-width:700px;margin:0 auto;background:#f0f4f8;padding:20px;">

  <!-- Header -->
  <div style="background:#0f2942;color:white;padding:24px 28px;border-radius:10px 10px 0 0;">
    <h1 style="margin:0;font-size:22px;font-weight:700;">🔍 能源趨勢週報</h1>
    <p style="margin:6px 0 0;font-size:13px;opacity:0.75;">{{WEEK_NUM}} &nbsp;·&nbsp; 分析區間 {{START_DATE}} ~ {{TODAY_DATE}} &nbsp;·&nbsp; 共 {{TOTAL_ARTICLES}} 篇文章</p>
  </div>

  <!-- 本週三大事件 -->
  <div style="background:#fff8e1;border-left:4px solid #f59e0b;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#92400e;margin:0 0 12px;font-size:16px;">📌 本週三大事件（近 7 天）</h2>
    <ol style="margin:0;padding-left:20px;line-height:1.8;">
      <li style="margin-bottom:8px;color:#374151;">{{WEEK_HIGHLIGHT_1}}</li>
      <li style="margin-bottom:8px;color:#374151;">{{WEEK_HIGHLIGHT_2}}</li>
      <li style="color:#374151;">{{WEEK_HIGHLIGHT_3}}</li>
    </ol>
  </div>

  <!-- 持續追蹤議題 -->
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#0f2942;font-size:16px;border-bottom:2px solid #0f2942;padding-bottom:8px;margin-top:0;">🎯 持續追蹤議題（近 28 天）</h2>
    {{TRACKED_TOPICS_HTML}}
  </div>

  <!-- 統計分析 -->
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#0f2942;font-size:16px;border-bottom:2px solid #0f2942;padding-bottom:8px;margin-top:0;">📊 各類別文章量趨勢（4 週）</h2>
    <pre style="font-family:monospace;font-size:13px;color:#374151;line-height:1.8;margin:0;">{{CATEGORY_CHART}}</pre>
    <div style="margin-top:16px;">
      <strong style="color:#374151;font-size:14px;">🔥 高頻關鍵字 Top 5：</strong>
      <span style="color:#6b7280;font-size:14px;">{{TOP_KEYWORDS}}</span>
    </div>
  </div>

  <!-- 本週代表文章 -->
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#1a3c5e;font-size:16px;border-bottom:2px solid #1a3c5e;padding-bottom:8px;margin-top:0;">🏛️ 本週政策法規（最多 3 篇）</h2>
    {{WEEK_POLICY_ARTICLES}}
  </div>
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#065f46;font-size:16px;border-bottom:2px solid #065f46;padding-bottom:8px;margin-top:0;">🔬 本週技術創新（最多 3 篇）</h2>
    {{WEEK_TECH_ARTICLES}}
  </div>
  <div style="background:white;padding:20px 24px;margin-top:2px;">
    <h2 style="color:#7c3aed;font-size:16px;border-bottom:2px solid #7c3aed;padding-bottom:8px;margin-top:0;">📈 本週市場動態（最多 3 篇）</h2>
    {{WEEK_MARKET_ARTICLES}}
  </div>

  <!-- Footer -->
  <div style="background:#374151;color:#d1d5db;padding:14px 24px;border-radius:0 0 10px 10px;font-size:12px;text-align:center;">
    <p style="margin:0;">基於 {{TOTAL_ARTICLES}} 篇文章的 28 天累積資料分析</p>
    <p style="margin:4px 0 0;opacity:0.7;">由 Claude Code Remote 自動生成</p>
  </div>

</body>
</html>
```

**持續追蹤議題的 HTML 片段**（每個議題一組，共 5 組）：

```html
<div style="margin-bottom:20px;padding-bottom:20px;border-bottom:1px solid #e5e7eb;">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
    <strong style="color:#1f2937;font-size:15px;">{{TOPIC_NAME}}</strong>
    <span style="font-size:12px;padding:2px 8px;border-radius:12px;background:{{TREND_BG}};color:{{TREND_COLOR}};">{{TREND_LABEL}}</span>
    <span style="color:#9ca3af;font-size:12px;">近 28 天 {{TOPIC_COUNT}} 篇</span>
  </div>
  <p style="margin:0;color:#4b5563;font-size:14px;line-height:1.6;">{{TOPIC_SUMMARY}}</p>
</div>
```

趨勢指標顏色：
- `↑ 升溫`：`background:#dcfce7; color:#166534`
- `→ 持平`：`background:#f3f4f6; color:#374151`
- `↓ 降溫`：`background:#fee2e2; color:#991b1b`
- `本期無新動態`：`background:#f3f4f6; color:#9ca3af`

若某類別本週無文章：
```html
<p style="color:#9ca3af;font-style:italic;font-size:14px;">本週此類別暫無新訊。</p>
```

---

## Step 6 — 推送至 GitHub（觸發 GitHub Actions 寄信）

1. 將 Step 5 產生的完整 HTML 寫入工作目錄：

```python
html_content = """{{FULL_HTML}}"""
with open("/tmp/energy-newsletter/energy_trend_output.html", "w", encoding="utf-8") as f:
    f.write(html_content)
print("✅ 趨勢週報 HTML 已寫入")
```

2. 執行 git push（這會觸發 GitHub Actions 自動寄信）：

```bash
cd /tmp/energy-newsletter
git config user.email "YOUR_EMAIL@gmail.com"
git config user.name "YOUR_NAME"
git add energy_trend_output.html
git commit -m "Weekly trend report {{WEEK_NUM}}"
git push
```

3. 結果回報：
   - 成功：回覆「✅ 能源趨勢週報 {{WEEK_NUM}} 已推送至 GitHub，共分析 N 篇文章，GitHub Actions 將自動寄出。」
   - 失敗：顯示錯誤訊息，並告知 HTML 已保存於工作目錄

---

## 品質控管檢查清單

在送出前，確認以下事項：
- [ ] 五大追蹤議題都有明確結論（或標示「本期無新動態」）
- [ ] 趨勢指標計算邏輯正確（前後期篇數比較）
- [ ] 三大事件確實來自近 7 天的文章
- [ ] 所有文章連結都是 JSON 中的原始 URL
- [ ] HTML 格式完整，無未替換的 `{{...}}` 佔位符
- [ ] 統計數字（總篇數、各議題篇數）與實際資料一致
