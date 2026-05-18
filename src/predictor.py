"""
Weighted Predictor v2.0
加權公式: 長期 30% + 近5年 20% + 近100期 30% + 遺漏值 20%
"""
import sys, os, random
from typing import List, Dict, Tuple
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from analyzer import MultiWindowAnalyzer


class WeightedPredictor:
    
    WEIGHTS = {
        "all":      0.30,
        "last_5y":  0.20,
        "last_100": 0.30,
        "missing":  0.20,
    }
    
    def __init__(self):
        self.analyzer = MultiWindowAnalyzer()
    
    def _normalize(self, d: Dict[int, int]) -> Dict[int, float]:
        max_v = max(d.values()) or 1
        return {k: v / max_v for k, v in d.items()}
    
    def compute_scores(self) -> Dict[int, float]:
        f_all  = self._normalize(self.analyzer.frequency("all"))
        f_5y   = self._normalize(self.analyzer.frequency("last_5y"))
        f_100  = self._normalize(self.analyzer.frequency("last_100"))
        miss   = self._normalize(self.analyzer.missing_values())
        
        scores = {}
        for i in range(1, 50):
            scores[i] = (
                f_all[i]  * self.WEIGHTS["all"] +
                f_5y[i]   * self.WEIGHTS["last_5y"] +
                f_100[i]  * self.WEIGHTS["last_100"] +
                miss[i]   * self.WEIGHTS["missing"]
            )
        return scores
    
    def validate_golden_structure(self, picks: List[int]) -> bool:
        """黃金結構驗證: 奇偶比 / 和值 / 區間分散"""
        if len(picks) != 6:
            return False
        odd = sum(1 for x in picks if x % 2)
        if not (2 <= odd <= 4):
            return False
        s = sum(picks)
        if not (110 <= s <= 190):
            return False
        # 區間分散：5 區間至少涵蓋 4 個
        zones = set((x - 1) // 10 for x in picks)
        if len(zones) < 4:
            return False
        return True
    
    def generate_combinations(self, n_combos: int = 5) -> List[Tuple[List[int], str]]:
        """產生 N 注組合，多策略"""
        scores = self.compute_scores()
        sorted_nums = sorted(scores, key=scores.get, reverse=True)
        
        combos = []
        
        # 策略 1: 純加權前 6 強
        c1 = sorted(sorted_nums[:6])
        combos.append((c1, "🔥 加權最高分"))
        
        # 策略 2: Top 12 中隨機抽 6
        attempts = 0
        while attempts < 100:
            c2 = sorted(random.sample(sorted_nums[:12], 6))
            if self.validate_golden_structure(c2):
                combos.append((c2, "⚖️ Top12 黃金結構"))
                break
            attempts += 1
        
        # 策略 3: 4 熱 + 2 冷
        attempts = 0
        while attempts < 100:
            hot = random.sample(sorted_nums[:10], 4)
            cold = random.sample(sorted_nums[-10:], 2)
            c3 = sorted(hot + cold)
            if self.validate_golden_structure(c3):
                combos.append((c3, "❄️ 冷熱平衡 (4熱+2冷)"))
                break
            attempts += 1
        
        # 策略 4: 久未開出的補開組合
        miss = self.analyzer.missing_values()
        long_missing = sorted(miss, key=miss.get, reverse=True)[:12]
        attempts = 0
        while attempts < 100:
            c4 = sorted(random.sample(long_missing, 6))
            if self.validate_golden_structure(c4):
                combos.append((c4, "⏰ 遺漏補開"))
                break
            attempts += 1
        
        # 策略 5: 隨機黃金結構
        attempts = 0
        while attempts < 200:
            c5 = sorted(random.sample(range(1, 50), 6))
            if self.validate_golden_structure(c5):
                combos.append((c5, "🎲 隨機黃金結構"))
                break
            attempts += 1
        
        return combos[:n_combos]
    
    def predict(self):
        print("=" * 70)
        print("🎯 Lotto v2.0 Weighted Prediction")
        print("=" * 70)
        print(f"權重設定: 全部 {self.WEIGHTS['all']:.0%}"
              f" / 近5年 {self.WEIGHTS['last_5y']:.0%}"
              f" / 近100期 {self.WEIGHTS['last_100']:.0%}"
              f" / 遺漏值 {self.WEIGHTS['missing']:.0%}")
        print()
        
        combos = self.generate_combinations(5)
        for i, (picks, strategy) in enumerate(combos, 1):
            print(f"第 {i} 注 [{strategy}]")
            print(f"   號碼: {' - '.join(f'{n:02d}' for n in picks)}")
            print(f"   和值: {sum(picks)} | 奇偶: {sum(1 for x in picks if x%2)}奇{6-sum(1 for x in picks if x%2)}偶")
            print()
        
        print("⚠️  彩券為獨立隨機事件，本推薦僅供娛樂參考")
        print("=" * 70)


if __name__ == "__main__":
    WeightedPredictor().predict()
