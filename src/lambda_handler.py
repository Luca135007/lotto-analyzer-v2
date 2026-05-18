"""AWS Lambda entry: weekly auto crawl + notify"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from crawler import LottoCrawler
from database import LottoDB
from predictor import WeightedPredictor
from notifier import send_line, format_combos


def handler(event, context):
    db = LottoDB()
    db.init_schema()
    
    # Incremental update
    crawler = LottoCrawler()
    latest = db.get_latest_date()
    new = crawler.fetch_recent(latest_known_date=latest)
    if new:
        db.save_draws(new)
    
    # Predict & notify
    combos = WeightedPredictor().generate_combinations(5)
    send_line(format_combos(combos))
    
    return {"statusCode": 200, "body": f"Updated {len(new)} draws"}
