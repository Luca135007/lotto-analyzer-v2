"""
Taiwan Lotto Crawler v2.0
- Full crawl from 2004/01/06 (new rule start)
- Incremental update mode
- Anti-ban: random delay, session reuse, exponential backoff
"""
import os, sys, time, random, argparse, logging
from datetime import datetime, date
from typing import List, Dict, Optional

import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("crawler")

# 大樂透新制起始日（49選6 + 特別號）
NEW_RULE_START = date(2004, 1, 6)


class LottoCrawler:
    BASE_URL = "https://www.pilio.idv.tw/lto/list.asp"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0 Safari/537.36",
            "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
        })
        self.delay_min = float(os.getenv("CRAWLER_DELAY_MIN", "1.0"))
        self.delay_max = float(os.getenv("CRAWLER_DELAY_MAX", "2.5"))
    
    def _polite_sleep(self):
        """禮貌延遲，避免被擋"""
        time.sleep(random.uniform(self.delay_min, self.delay_max))
    
    @retry(stop=stop_after_attempt(3),
           wait=wait_exponential(multiplier=2, min=2, max=10))
    def _fetch_page(self, page: int = 1) -> str:
        """抓單頁（含重試）"""
        params = {"page": page}
        resp = self.session.get(self.BASE_URL, params=params, timeout=15)
        resp.raise_for_status()
        resp.encoding = "big5"
        return resp.text
    
    def _parse_page(self, html: str) -> List[Dict]:
        """解析開獎表格"""
        soup = BeautifulSoup(html, "lxml")
        draws = []
        
        for row in soup.select("table tr"):
            cols = [td.get_text(strip=True) for td in row.select("td")]
            if len(cols) < 8:
                continue
            try:
                # 解析日期 (例: 2024/05/15)
                date_str = cols[1].replace(".", "/").replace("-", "/")
                draw_date = datetime.strptime(date_str, "%Y/%m/%d").date()
                
                # 過濾舊制
                if draw_date < NEW_RULE_START:
                    continue
                
                nums = sorted(int(x) for x in cols[2:8])
                special = int(cols[8]) if len(cols) > 8 and cols[8].isdigit() else None
                
                # 驗證號碼範圍
                if not all(1 <= n <= 49 for n in nums):
                    continue
                
                draws.append({
                    "draw_date": draw_date,
                    "n1": nums[0], "n2": nums[1], "n3": nums[2],
                    "n4": nums[3], "n5": nums[4], "n6": nums[5],
                    "special": special,
                })
            except (ValueError, IndexError) as e:
                log.debug(f"Parse skip: {e}")
                continue
        
        return draws
    
    def fetch_full(self, max_pages: int = 100) -> List[Dict]:
        """全量抓取（從 2004 年開始）"""
        log.info("🚀 Full crawl mode: from 2004-01-06 to now")
        all_draws = []
        seen_dates = set()
        
        for page in tqdm(range(1, max_pages + 1), desc="Crawling"):
            try:
                html = self._fetch_page(page)
                draws = self._parse_page(html)
                
                if not draws:
                    log.info(f"Page {page}: no data, stop.")
                    break
                
                # 偵測是否到達 2004 年之前
                new_draws = [d for d in draws if d["draw_date"] not in seen_dates]
                for d in new_draws:
                    seen_dates.add(d["draw_date"])
                all_draws.extend(new_draws)
                
                # 如果這頁的最舊資料已經是 2004 年初，可以停了
                oldest = min(d["draw_date"] for d in draws)
                if oldest <= NEW_RULE_START:
                    log.info(f"Reached new rule start. Stopping.")
                    break
                
                self._polite_sleep()
            except Exception as e:
                log.warning(f"Page {page} failed: {e}")
                continue
        
        log.info(f"✅ Full crawl done. Total: {len(all_draws)} draws")
        return all_draws
    
    def fetch_recent(self, latest_known_date: Optional[date] = None,
                     max_pages: int = 3) -> List[Dict]:
        """增量抓取：只抓比 latest_known_date 新的"""
        log.info(f"🔄 Incremental mode (latest known: {latest_known_date})")
        new_draws = []
        
        for page in range(1, max_pages + 1):
            html = self._fetch_page(page)
            draws = self._parse_page(html)
            if not draws:
                break
            
            if latest_known_date:
                fresh = [d for d in draws if d["draw_date"] > latest_known_date]
            else:
                fresh = draws
            
            new_draws.extend(fresh)
            
            # 如果這頁全部都是舊資料，可以停了
            if latest_known_date and all(d["draw_date"] <= latest_known_date for d in draws):
                break
            
            self._polite_sleep()
        
        log.info(f"✅ Found {len(new_draws)} new draws")
        return new_draws


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["full", "incremental"], default="incremental")
    args = parser.parse_args()
    
    crawler = LottoCrawler()
    
    # 延遲匯入避免循環依賴
    from database import LottoDB
    db = LottoDB()
    db.init_schema()
    
    if args.mode == "full":
        draws = crawler.fetch_full()
    else:
        latest = db.get_latest_date()
        draws = crawler.fetch_recent(latest_known_date=latest)
    
    if draws:
        inserted = db.save_draws(draws)
        log.info(f"💾 Inserted {inserted} new records to DB")
    else:
        log.info("Nothing to update.")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__))
    main()
