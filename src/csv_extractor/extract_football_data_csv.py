import requests
import logging
from s3_client import wait_for_s3, get_s3_client, ensure_bucket_exist, upload_csv
from datetime import datetime, timezone
import time
import os

BASE_URL = os.environ['FOOTBALL_DATA_CSV_URL']
SEASONS = [2425, 2526]
BUCKET = "raw"
DIVISION = "E0" #para premier league

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def run():
   
    s3_client = get_s3_client()
    wait_for_s3(s3_client)

    ingested_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ensure_bucket_exist(s3_client, BUCKET)

    for season in SEASONS:
        logger.info("extraindo csv da temporada %d...", season)
        url = f"{BASE_URL}/{season}/{DIVISION}.csv"
        data = requests.get(url, timeout=30)
        data.raise_for_status()
        key = f"football-data-csv/season={season}/ingested_at={ingested_at}/{DIVISION}.csv"
        upload_csv(s3_client, BUCKET, key, data.content, content_type="text/csv")
        time.sleep(6)

    logger.info("extração concluída")

if __name__ == "__main__":
    run()