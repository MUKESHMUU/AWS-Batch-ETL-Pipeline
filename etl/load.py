import json
import boto3
import yaml
from utils.logger import get_logger

logger = get_logger(__name__)

with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

S3_BUCKET = config['S3_BUCKET']
s3 = boto3.client('s3')

def load_data(cleaned_key):
    logger.info("Starting Data Curation")

    obj = s3.get_object(Bucket=S3_BUCKET, Key=cleaned_key)
    data = json.loads(obj['Body'].read())

    curated = sorted(
        data, key = lambda x:x["price_usd"], reverse=True
    )[:10]

    curated_key = cleaned_key.replace("cleaned/","curated")

    s3.put_object(
        Bucket=S3_BUCKET,
        Key=curated_key,
        Body=json.dumps(curated),
    )

    logger.info(f"Curated data stored at {curated_key}")
