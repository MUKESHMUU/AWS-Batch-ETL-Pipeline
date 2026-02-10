import json
import boto3
import requests
import yaml
from datetime import datetime
from etl.extract import s3
from utils.logger import get_logger

logger = get_logger(__name__)
with open("config.yaml","r") as f:
    config = yaml.safe_load(f)

S3_BUCKET = config["s3"]["bucket"]

REQUIRED_FIELDS = ["id","symbol","priceUsd"]

def transform_data(raw_key):
    logger.info("Starting Data Transformation")

    obj = s3.get_object(S3_BUCKET,raw_key)
    raw_data = json.loads(obj["Body"].read())

    cleaned = []
    seen_ids = set()

    for record in raw_data:
        if not all(field in record for field in REQUIRED_FIELDS):
            continue

        if record["id"] in seen_ids:
            continue

        try:
            price = float(record["priceUsd"])
            if price <= 0:
                continue
        except Exception as e:
            print(e)
            continue

        cleaned.append({
            "id": record["id"],
            "symbol": record["symbol"],
            "priceUsd": price,
            "ingestion_date": str(datetime.utcnow().date())
        })

        seen_ids.add(record["id"])

    cleaned_key = raw_key.replace("raw/","cleaned/")

    s3.put_object(
        Bucket=S3_BUCKET,
        Key=cleaned_key,
        Body=json.dumps(cleaned)
    )

    logger.info(f"Transformation Complete: {cleaned_key}")
    return cleaned_key
