from dataclasses import dataclass

import boto3
from botocore.client import BaseClient


@dataclass(frozen=True)
class SQSClientConfig:
    region_name: str
    endpoint_url: str | None = None
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None


def create_sqs_client(config: SQSClientConfig) -> BaseClient:
    return boto3.client(
        "sqs",
        region_name=config.region_name,
        endpoint_url=config.endpoint_url,
        aws_access_key_id=config.aws_access_key_id,
        aws_secret_access_key=config.aws_secret_access_key,
    )
