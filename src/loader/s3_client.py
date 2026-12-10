import os
import boto3
import logging
import json
import io
import time

from botocore.exceptions import (
ClientError, 
ConnectionError, 
ConnectionTimeoutError, 
EndpointConnectionError,
ReadTimeOutError
)

from botocore.config import Config

logger = logging.getLogger(__name__)

def wait_for_s3(client, attempts=10):
    for attempt in range(1, attempts + 1):
        try:
          client.list_buckets()
          logger.info("S3 service is available")
          return
        except (
                ConnectionError, 
                ConnectionTimeoutError, 
                EndpointConnectionError,
                ReadTimeOutError
                ):
          if attempt == attempts:
            raise
          delay = min(2 ** (attempt - 1), 10)
          logger.warning("S3 service ainda não está disponível ainda. Nova tentantiva em %ds (%d/%d)", delay, attempt, attempts)
          time.sleep(delay)

def get_s3_client():
    S3_ENDPOINT = os.environ['S3_ENDPOINT']
    return boto3.client(
        "s3",
        endpoint_url=os.environ["S3_ENDPOINT"],
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
        region_name=os.environ.get("S3_REGION"),
    )

def upload_json(client, bucket:str, key:str, payload:dict):
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    client.put_object(Bucket=bucket, Key=key, Body=io.BytesIO(body), ContentType="application/json")
    logger.info("Gravado s3://%s/%s (%d bytes) ", bucket, key, len(body))


def upload_csv(minio_client, bucket:str, key:str, content: bytes, content_type:str):
    minio_client.put_object(Bucket=bucket, Key=key, Body=io.BytesIO(content), ContentType=content_type)
    logger.info("Gravado s3://%s/%s (%d bytes) ", bucket, key, len(content))

def read_bytes(client, bucket:str, key:str):
    response = client.get_object(Bucket=bucket, Key=key)
    body = response["Body"]
    try:
        return body.read()
    finally:
       body.close()

def read_json(client, bucket:str, key:str):
    try:
        data = json.loads(read_bytes(client, bucket, key).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Erro ao ler JSON de s3://{bucket}/{key}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"O JSON de s3://{bucket}/{key}: tem que ser objecto")
    return data