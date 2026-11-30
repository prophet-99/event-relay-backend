from collections.abc import Generator
from uuid import uuid4

import pytest

from app.outbox_events.infrastructure.sqs.client import (
    SQSClientConfig,
    create_sqs_client,
)
from app.settings.app_settings import get_app_settings


@pytest.fixture
def sqs_test_queue_url() -> Generator[str, None, None]:
    app_settings = get_app_settings()
    sqs_client = create_sqs_client(
        config=SQSClientConfig(
            region_name=app_settings.aws_region,
            endpoint_url=app_settings.sqs_endpoint_url,
            aws_access_key_id=app_settings.aws_access_key_id,
            aws_secret_access_key=app_settings.aws_secret_access_key,
        )
    )
    queue_name = f"event-relay-test-{uuid4()}"
    response = sqs_client.create_queue(QueueName=queue_name)
    queue_url = response["QueueUrl"]

    try:
        yield queue_url
    finally:
        sqs_client.delete_queue(QueueUrl=queue_url)
