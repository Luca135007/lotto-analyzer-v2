"""LINE Notify Pusher"""
import os, requests
from dotenv import load_dotenv
load_dotenv()


def send_line(message: str) -> bool:
    token = os.getenv("LINE_NOTIFY_TOKEN")
    if not token:
        print("LINE_NOTIFY_TOKEN not set, skip.")
        return False
    
    resp = requests.post(
        "https://notify-api.line.me/api/notify",
        headers={"Authorization": f"Bearer {token}"},
        data={"message": message},
        timeout=10,
    )
    return resp.status_code == 200


def format_combos(combos):
    lines = ["\n🎰 本期大樂透推薦"]
    for i, (picks, strategy) in enumerate(combos, 1):
        nums = " ".join(f"{n:02d}" for n in picks)
        lines.append(f"{i}. {strategy}\n   {nums}")
    lines.append("\n⚠️ 僅供娛樂參考")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    from predictor import WeightedPredictor
    p = WeightedPredictor()
    combos = p.generate_combinations(5)
    msg = format_combos(combos)
    print(msg)
    send_line(msg)
