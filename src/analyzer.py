"""
Multi-Window Analyzer v2.0
分析三個時間窗：全部 / 近5年 / 近100期
"""
import sys, os
from datetime import date, timedelta
from collections import Counter
from typing import Dict, List
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from database import LottoDB


class MultiWindowAnalyzer:
    """多時間窗分析器"""
    
    WINDOWS = {
        "all":       {"label": "全部 (2004~)",     "since": date(2004, 1, 6), "limit": None},
        "last_5y":   {"label": "近 5 年",            "since": None,             "limit": 520},
        "last_100":  {"label": "近 100 期",          "since": None,             "limit": 100},
        "last_30":   {"label": "近 30 期",           "since": None,             "limit": 30},
    }
    
    def __init__(self):
        self.db = LottoDB()
    
    def _to_df(self, rows: List[Dict]) -> pd.DataFrame:
        df = pd.DataFrame(rows)
        if df.empty:
            return df
        df["draw_date"] = pd.to_datetime(df["draw_date"])
        return df
    
    def frequency(self, window: str = "all") -> Dict[int, int]:
        """號碼頻率（含特別號可選）"""
        cfg = self.WINDOWS[window]
        rows = self.db.fetch_draws(since=cfg["since"], limit=cfg["limit"])
        df = self._to_df(rows)
        if df.empty:
            return {i: 0 for i in range(1, 50)}
        
        nums = df[["n1","n2","n3","n4","n5","n6"]].values.flatten()
        c = Counter(nums.tolist())
        return {i: c.get(i, 0) for i in range(1, 50)}
    
    def missing_values(self) -> Dict[int, int]:
        """各號碼距今多少期未開出"""
        rows = self.db.fetch_draws(limit=200)
        missing = {i: 999 for i in range(1, 50)}
        for idx, row in enumerate(rows):  # 已經 DESC 排序
            for col in ["n1","n2","n3","n4","n5","n6"]:
                n = row[col]
                if missing[n] == 999:
                    missing[n] = idx
        return missing
    
    def report(self):
        """印出多時間窗統計報告"""
        print("=" * 70)
        print("📊 Taiwan Lotto Multi-Window Analysis Report")
        print("=" * 70)
        
        total = self.db.count()
        print(f"資料庫總期數: {total}")
        print()
        
        for key, cfg in self.WINDOWS.items():
            freq = self.frequency(key)
            sorted_freq = sorted(freq.items(), key=lambda x: -x[1])
            top10 = sorted_freq[:10]
            cold10 = sorted_freq[-10:]
            
            print(f"\n🔍 時間窗: {cfg['label']}")
            print(f"  熱門 Top 10: {', '.join(f'{n:02d}({c})' for n, c in top10)}")
            print(f"  冷門 Bot 10: {', '.join(f'{n:02d}({c})' for n, c in cold10)}")
        
        miss = self.missing_values()
        print("\n⏰ 遺漏值最久 Top 10:")
        for n, m in sorted(miss.items(), key=lambda x: -x[1])[:10]:
            print(f"  {n:02d}: {m} 期未開出")
        print("=" * 70)


if __name__ == "__main__":
    MultiWindowAnalyzer().report()
