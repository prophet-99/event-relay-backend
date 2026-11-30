from unittest.mock import patch

from app.outbox_events.infrastructure.sqs.client import (
    SQSClientConfig,
    create_sqs_client,
)


def test_create_sqs_client_uses_configured_credentials() -> None:
    config = SQSClientConfig(
        region_name="us-west-1",
        endpoint_url="http://localhost:4566",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )

    with patch(
        "app.outbox_events.infrastructure.sqs.client.boto3.client"
    ) as boto3_client:
        create_sqs_client(config=config)

    boto3_client.assert_called_once_with(
        "sqs",
        region_name="us-west-1",
        endpoint_url="http://localhost:4566",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
