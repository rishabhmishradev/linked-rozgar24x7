from __future__ import annotations

import argparse
from typing import Any

import boto3

from app.storage.ats_submission_store import AtsSubmissionStore, normalize_submission_item


def _scan_items(table: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    response = table.scan()
    items.extend(response.get("Items", []))

    while "LastEvaluatedKey" in response:
        response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response.get("Items", []))

    return items


def main() -> None:
    parser = argparse.ArgumentParser(description="Rewrite ATS DynamoDB rows to the normalized 8-column shape.")
    parser.add_argument("--table-name", default="resume-ats-submission")
    parser.add_argument("--region", default="ap-south-1")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    dynamodb = boto3.resource("dynamodb", region_name=args.region)
    table = dynamodb.Table(args.table_name)
    items = _scan_items(table)

    print(f"Scanned {len(items)} items from {args.table_name}")

    rewritten = 0
    for item in items:
        normalized = normalize_submission_item(item, aws_region=args.region)
        if args.dry_run:
            print(normalized)
        else:
            table.put_item(Item=normalized)
        rewritten += 1

    action = "Would rewrite" if args.dry_run else "Rewrote"
    print(f"{action} {rewritten} items")


if __name__ == "__main__":
    main()
