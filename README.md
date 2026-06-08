# energy-newsletter-automation
# 每日能源快報自動化 — Claude Code + GitHub Actions

> **Zero-server, zero-wakeup automated energy news digest delivered to your inbox.**  
> **完全雲端、不需本機開機的每日能源新聞電子報自動化系統。**

每天自動抓取全球 12 個能源新聞來源，由 Claude AI 分類摘要，生成 HTML 電子報寄送到信箱。每週一額外發送 28 天趨勢週報，追蹤 5 大持續性議題。  
Automatically scrapes 12 global energy news sources daily, classifies and summarizes with Claude AI, generates an HTML digest, and delivers it to your inbox. Every Monday, a 28-day trend report tracking 5 persistent topics is also sent.

---

## Architecture / 架構

```
Claude Code Remote (CCR)              GitHub (private repo)        Gmail
┌─────────────────────────┐           ┌───────────────────────┐
│  Daily Agent (11:00)    │           │  energy-newsletter/   │
│  Step 0: git clone      │           │  ├── energy_news_     │
│  Step 1: get date       │─git push─▶│  │   output.html      │─Actions─▶ smtp.gmail.com ──▶ Inbox
│  Step 2: scrape news    │           │  ├── energy_trend_    │
│  Step 3: classify       │           │  │   output.html      │
│  Step 4: pick highlights│           │  └── archive/         │
│  Step 5: generate HTML  │           │      YYYY-MM-DD.json  │
│  Step 5.5: save JSON    │           └───────────────────────┘
│  Step 6: git push ──────┘                     │
└─────────────────────────┘            GitHub Actions triggers
                                       python3 send_email.py
┌─────────────────────────┐
│  Weekly Agent (Mon)     │
│  Step 0: git clone      │
│  Step 1: get date range │
│  Step 2: read 28d JSON  │
│  Step 3: analyze topics │
│  Step 4: statistics     │
│  Step 5: generate HTML  │
│  Step 6: git push ──────┘
└─────────────────────────┘
```

**CCR (Claude Code Remote)** runs on Anthropic's cloud on a cron schedule — no local machine required.  
**GitHub Actions** detects each HTML push and calls `send_email.py` via Gmail SMTP.

---

## Prerequisites / 前置需求

| 需求 | 說明 |
|---|---|
| [Claude.ai Pro/Max](https://claude.ai) | CCR (Remote Agent) 功能需要訂閱 |
| GitHub account | 存放 HTML 輸出與觸發 Actions |
| Gmail + App Password | SMTP 寄信（不需 OAuth） |
| [Firecrawl MCP](https://www.firecrawl.dev/) | 新聞抓取工具，需在 claude.ai 帳號中連接 |

---

## Setup Guide / 安裝教學

### Step 1 — 建立私有 GitHub Repo

1. 在 GitHub 建立一個 **private** repo，名稱建議：`energy-newsletter`
2. 將以下檔案加入 repo 根目錄（從本 repo 複製）：
   - `send_email.py`
   - `.github/workflows/send-email.yml`
   - `.github/workflows/send-trend-email.yml`
   - `archive/.gitkeep`
3. 建立兩個空的佔位檔（GitHub Actions 監測這些路徑）：
   - `energy_news_output.html`（可以是空檔案）
   - `energy_trend_output.html`（可以是空檔案）

### Step 2 — 設定 GitHub Actions Secrets

前往 GitHub repo → **Settings → Secrets and variables → Actions**，新增：

| Secret 名稱 | 填入值 | 說明 |
|---|---|---|
| `GMAIL_USER` | `you@gmail.com` | Gmail 寄件帳號 |
| `GMAIL_PASS` | `xxxx xxxx xxxx xxxx` | Gmail App Password（16 碼） |
| `RECIPIENT` | `you@gmail.com` | 收件地址（可與寄件者相同） |

**取得 Gmail App Password：**
1. 前往 [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. 確認已開啟兩步驟驗證
3. 建立新的 App Password，選擇「郵件」
4. 複製 16 碼密碼

### Step 3 — 取得 GitHub Personal Access Token (PAT)

1. 前往 **GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)**
2. 點「Generate new token (classic)」
3. 勾選 **`repo`** scope（不需要 `workflow` scope）
4. 複製 token（格式：`ghp_xxxxxxxx...`）

> ⚠️ 這個 token 將嵌入 CCR Routine prompt，請妥善保管。  
> CCR Routine 的 prompt 只有你自己的帳號可以看到，不會公開。

### Step 4 — 設定每日快報 CCR Routine

1. 前往 [claude.ai/code/routines](https://claude.ai/code/routines)
2. 點擊「**New Routine**」
3. 填入設定：
   - **Name**: Daily Energy Newsletter
   - **Schedule (cron)**: `0 3 * * *`（UTC 03:00 = 台灣時間 11:00；依你的時區調整）
   - **Model**: claude-sonnet-4-6
   - **MCP Tools**: 啟用 Firecrawl
4. 開啟 `prompts/daily_news_curator.md`，將以下佔位符替換為你的實際資訊：

   | 佔位符 | 替換為 |
   |---|---|
   | `YOUR_GITHUB_PAT` | 你的 GitHub PAT（`ghp_xxx...`） |
   | `YOUR_GITHUB_USERNAME` | 你的 GitHub 帳號名稱 |
   | `YOUR_EMAIL@gmail.com` | 你的 Gmail 地址 |
   | `YOUR_NAME` | 你的姓名 |

5. 將替換後的 prompt 完整貼入 Routine 的 prompt 欄位
6. 儲存並啟用

### Step 5 — 設定每週趨勢週報 CCR Routine

1. 重複 Step 4，但使用不同設定：
   - **Name**: Weekly Energy Trend Report
   - **Schedule (cron)**: `0 3 * * 1`（每週一 UTC 03:00）
   - Prompt 使用 `prompts/weekly_trend_curator.md`（同樣替換佔位符）

### Step 6 — 測試

1. 前往 [claude.ai/code/routines](https://claude.ai/code/routines) 點「**Run now**」手動觸發
2. 等待 5–10 分鐘
3. 檢查：
   - GitHub repo → 確認 `energy_news_output.html` 已被推送
   - GitHub → Actions → 確認 workflow 執行成功（綠色勾號）
   - 你的信箱 → 確認電子報已收到

---

## File Structure / 檔案結構

### 本 repo（教學模板）

```
energy-newsletter-automation/
├── README.md
├── send_email.py                      ← 寄信腳本（讀取環境變數，無硬編碼憑證）
├── .github/
│   └── workflows/
│       ├── send-email.yml             ← 偵測 energy_news_output.html push 後觸發
│       └── send-trend-email.yml       ← 偵測 energy_trend_output.html push 後觸發
├── prompts/
│   ├── daily_news_curator.md          ← Daily CCR Routine prompt（含佔位符）
│   └── weekly_trend_curator.md        ← Weekly CCR Routine prompt（含佔位符）
└── archive/
    └── .gitkeep
```

### 你的私有 GitHub Repo

```
energy-newsletter/
├── .github/
│   └── workflows/
│       ├── send-email.yml
│       └── send-trend-email.yml
├── archive/
│   └── YYYY-MM-DD.json               ← Daily Agent 每天存入
├── send_email.py
├── energy_news_output.html           ← Daily Agent 每天更新
└── energy_trend_output.html          ← Weekly Agent 每週一更新
```

---

## Customization / 客製化

### 更換新聞來源
修改 `prompts/daily_news_curator.md` 的 Step 2 表格，替換成你感興趣的新聞網站 URL。

### 更換追蹤議題
修改 `prompts/weekly_trend_curator.md` 的 Step 3 表格，更新議題名稱與關鍵字。

### 更換發送時間
修改 CCR Routine 的 cron 設定。使用 [crontab.guru](https://crontab.guru/) 轉換時區。
- `0 3 * * *` = UTC 03:00 = 台灣時間 11:00
- `0 0 * * *` = UTC 00:00 = 台灣時間 08:00

### 更換語言
在 prompt 中將「繁體中文」改為你偏好的語言，AI 就會以該語言輸出。

### 更換新聞主題
這套架構適用於任何主題（科技、財經、體育等）。只需修改 prompt 中的新聞來源 URL 和分類名稱即可。

---

## Troubleshooting / 排錯

| 問題 | 原因 | 解法 |
|---|---|---|
| CCR 無法直接寄信 | CCR 沙箱封鎖 SMTP port | 本架構已透過 git push → GitHub Actions 繞過此限制 |
| GitHub Actions 寄信失敗 | Secrets 設定錯誤 | 確認三個 Secret 的值都正確，無多餘空格 |
| workflow 檔案無法透過 API 更新 | PAT 缺少 `workflow` scope | 直接在 GitHub 網頁 UI 編輯 workflow 檔案 |
| Gmail 驗證失敗 | App Password 失效 | 重新至 myaccount.google.com/apppasswords 產生新密碼 |
| 找不到文章 | 付費牆或網站改版 | 在 prompt 的 Step 2 更換其他來源 URL |
| PAT 認證失敗 | Token 過期或 scope 不足 | 重新產生 PAT（需有 `repo` scope） |

---

## How It Works (Technical Detail) / 技術細節

1. **CCR Daily Agent** runs at UTC 03:00 every day on Anthropic's cloud
2. It clones your private GitHub repo to `/tmp/energy-newsletter/`
3. Uses Firecrawl MCP to scrape 12 news sources
4. Generates HTML and saves a JSON archive entry
5. Pushes both files back to GitHub
6. GitHub Actions detects the push and calls `send_email.py`
7. `send_email.py` reads credentials from GitHub Secrets and sends via Gmail SMTP

The Weekly Agent reads all JSON files accumulated in `archive/` over 28 days to produce trend analysis — no external database needed.

---

## License / 授權

MIT License. Fork freely and adapt to any news domain.  
MIT 授權，歡迎 fork 並改造為任何主題的新聞電子報。
