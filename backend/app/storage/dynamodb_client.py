
import boto3
from botocore.exceptions import ClientError
from decimal import Decimal

AWS_REGION = "ap-southeast-2"
TABLE_NAME = "CloudSentinelIncidents"


def get_incidents_table():
    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    return dynamodb.Table(TABLE_NAME)


def upload_incidents(incidents):
    table = get_incidents_table()
    newly_uploaded = []

    for incident in incidents:
        try:
            table.put_item(
                Item=incident,
                ConditionExpression="attribute_not_exists(incident_id)"
            )
            newly_uploaded.append(incident)

        except ClientError as error:
            if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                continue
            raise

    return newly_uploaded


def convert_decimals(value):
    """Convert DynamoDB Decimal values into JSON-compatible numbers."""
    if isinstance(value, list):
        return [convert_decimals(item) for item in value]

    if isinstance(value, dict):
        return {key: convert_decimals(item) for key, item in value.items()}

    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)

    return value


def get_incidents():
    table = get_incidents_table()
    response = table.scan()
    items = response.get("Items", [])

    while "LastEvaluatedKey" in response:
        response = table.scan(
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        items.extend(response.get("Items", []))

    items = [convert_decimals(item) for item in items]

    return sorted(
        items,
        key=lambda item: item.get("detected_at", ""),
        reverse=True
    )


def get_incident_by_id(incident_id):
    table = get_incidents_table()
    response = table.get_item(Key={"incident_id": incident_id})

    item = response.get("Item")
    return convert_decimals(item) if item else None

def update_incident_status(incident_id, status):
    allowed_statuses = {"OPEN", "INVESTIGATING", "RESOLVED"}

    if status not in allowed_statuses:
        raise ValueError("Invalid incident status")

    table = get_incidents_table()

    try:
        response = table.update_item(
            Key={"incident_id": incident_id},
            UpdateExpression="SET #status = :status",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={":status": status},
            ConditionExpression="attribute_exists(incident_id)",
            ReturnValues="ALL_NEW"
        )

        return convert_decimals(response["Attributes"])

    except ClientError as error:
        if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return None
        raise
