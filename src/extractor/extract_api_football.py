import requests
import logging
import time
import os
from datetime import datetime, timezone
from s3_client import wait_for_s3, get_s3_client, ensure_bucket_exist, upload_json

MAX_RETRIES = 3
BASE_URL = os.environ['FOOTBALL_DATA_API_URL']
SEASONS = [2024, 2025] #na api 2024 é epoca 2024/2025 e 2025 é epoca 2025/2026
COMPETITION = "PL"
BUCKET = "raw"
SECONDS_BETWEEN_CALLS = 6


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def get_api_content(url: str, token: str):

    header = {
        'X-Auth-Token': token
    }
    for i in range(1, MAX_RETRIES + 1):
        response = requests.get(url, headers=header, timeout=30)

        if (response.status_code == 200):
            return response.json()
        if (response.status_code == 429):
            waiting_time = int(response.headers.get("Retry-After", 60))
            logger.warning("Rate limit atingido, aguardadndo %ds. tentativas(%d/%d)", waiting_time, i, MAX_RETRIES)
            time.sleep(waiting_time)
            continue

        response.raise_for_status();
    raise RuntimeError(f"Falhou apos {MAX_RETRIES}: {url}")
        


def run():
    token = os.environ["FOOTBALL_DATA_API_TOKEN"]
    ingested_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    client = get_s3_client()
    wait_for_s3(client)
    ensure_bucket_exist(client, BUCKET)

    for season in SEASONS:

        logger.info("extraindo a época %d...", season)

        matches = get_api_content(f"{BASE_URL}/competitions/{COMPETITION}/matches?season={season}", token)
        upload_json(client, BUCKET, f"api-football-data/matches/season={season}/ingested_at={ingested_at}/matches.json", matches)

        time.sleep(SECONDS_BETWEEN_CALLS)

        teams = get_api_content(f"{BASE_URL}/competitions/{COMPETITION}/teams?season={season}", token)
        upload_json(client, BUCKET, f"api-football-data/times/season={season}/ingested_at={ingested_at}/times.json", teams)

        time.sleep(SECONDS_BETWEEN_CALLS)

    logger.info("extracao concluida")

if __name__ == "__main__":
    run()