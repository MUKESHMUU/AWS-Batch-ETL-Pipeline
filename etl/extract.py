import json
import requests
import boto3
import yaml
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)
with open("config.yml", 'r') as f:
    config = yaml.safe_load(f)

S3_BUCKET = config["s3"]["bucket"]
API_URL = config["api"]["url"]

s3 = boto3.client("s3")

def extract_data():
    logger.info("Starting Data Extraction")

    response = requests.get(API_URL,timeout=10)
    response.raise_for_status()
    data = response.json()["data"]

    date = datetime.utcnow().date()
    s3_key = f"raw/date={date}/crypto.json"

    try:
        s3.head_object(Bucket=S3_BUCKET, Key=s3_key)
        logger.info("Raw Data already Exists, Skipping Extraction")
        return s3_key
    except Exception as e:
        print(e)

    s3.put_object(
        Bucket = S3_BUCKET,
        Key = s3_key,
        Body = json.dumps(data)
    )

    logger.info(f"Data Extracted and Stored at {s3_key}")
    return s3_key

