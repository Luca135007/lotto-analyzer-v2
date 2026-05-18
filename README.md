# 🎰 Taiwan Lotto Analyzer v2.0

> 從 2004/01 至今的完整大樂透統計分析系統  
> 多時間窗加權 + 增量更新 + 雲端部署

## 🆕 v2.0 更新內容

- ✅ 從 2004 年新制起始日開始抓取（約 2,300+ 期）
- ✅ 多時間窗加權分析（全部 / 近5年 / 近100期）
- ✅ 增量更新模式（只抓新資料）
- ✅ 防爬蟲被擋機制（隨機延遲、Session、退避重試）
- ✅ Streamlit Dashboard 加上時間窗切換
- ✅ 完整錯誤處理與斷點續傳

## 📦 專案結構

```
lotto-analyzer-v2/
├── src/
│   ├── crawler.py           # 爬蟲（全抓 + 增量）
│   ├── database.py          # PostgreSQL 連線
│   ├── analyzer.py          # 多時間窗分析
│   ├── predictor.py         # 加權推薦演算法
│   ├── notifier.py          # LINE Notify
│   └── lambda_handler.py    # AWS Lambda
├── sql/schema.sql
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── terraform/               # AWS IaC
├── streamlit_app/
│   └── dashboard.py         # 含時間窗切換
└── tests/
```

## 🚀 快速啟動

```bash
# 1. 起 PostgreSQL
cd docker && docker-compose up -d postgres

# 2. 安裝套件
pip install -r requirements.txt
cp .env.example .env

# 3. 第一次：全量抓取（約 2~3 分鐘）
python src/crawler.py --mode=full

# 4. 之後：增量更新（每週跑一次）
python src/crawler.py --mode=incremental

# 5. 分析報告（多時間窗）
python src/analyzer.py

# 6. 看推薦號碼
python src/predictor.py

# 7. Dashboard
streamlit run streamlit_app/dashboard.py
```

## 🧠 加權演算法

```
最終評分 = 長期頻率(2004~)  × 30%
        + 近5年熱度          × 20%
        + 近100期熱度        × 30%
        + 遺漏值補開           × 20%
```

## ⚠️ 重要提醒

- 2004/01/06 之前是舊制（42選6），**已自動過濾**
- 彩券為獨立隨機事件，統計僅供娛樂參考
- 建議每月預算控制在 NT$2,000 以內
