import os
import boto3
import loggin
import json
import io

from botocore.exceptions import ClientError

logger = loggin.getLogger(__name__)

def get_s3_client():
    S3_ENDPOINT = so.environ['S3_ENDPOINT']
    return boto3.client(
        "s3",
        endpoint_url=os.environ["S3_ENDPOINT"],
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
        region_name=os.environ.get("S3_REGION"),
    )

def ensure_bucket_exist(client, bucket: str):
    try:
        client.head_bucket(Bucket=bucket)
    except ClientError:
        logger.info("bucket '%s' nao existe. criando...", bucket)
        client.create_bucket(Bucket=bucket)

def upload_json(client, bucket:str, key:str, payload:dict):
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    client.put_object(Bucket=bucket, Key=key, Body=io.BytesIO(body), ContentType="application/json")
    logger.info("Gravado s3://%s/%s (%d bytes) ", bucket, key, len(body))


def upload_csv(minio_client, bucket:str, key:str, content: bytes, content_type:str):
    minio_client.put_object(Bucket=bucket, Key=key, Body=io.BytesIO(content), ContentType=content_type)
    logger.info("Gravado s3://%s/%s (%d bytes) ", bucket, key, len(content))
