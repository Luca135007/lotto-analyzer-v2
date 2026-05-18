"""驗證黃金結構演算法"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from predictor import WeightedPredictor

def test_validate_structure():
    p = WeightedPredictor()
    # 合格組合
    assert p.validate_golden_structure([3, 12, 18, 25, 33, 47]) is True
    # 全偶數（不合格）
    assert p.validate_golden_structure([2, 4, 6, 8, 10, 12]) is False
    # 和值過低
    assert p.validate_golden_structure([1, 2, 3, 4, 5, 6]) is False

if __name__ == "__main__":
    test_validate_structure()
    print("✅ All tests passed")
