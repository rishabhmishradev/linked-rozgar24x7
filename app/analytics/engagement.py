"""CloudWatch-backed engagement tracking helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import importlib
import json
import logging
import os
import re
from typing import Any


_DEFAULT_AWS_REGION = "ap-south-1"
_DEFAULT_NAMESPACE = "ResumeBuilder/Engagement"
_DEFAULT_ENVIRONMENT = "local"
_DIMENSION_SANITIZE_RE = re.compile(r"[^A-Za-z0-9_.:/-]+")

logger = logging.getLogger(__name__)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _coerce_timestamp(value: datetime | None) -> datetime:
    if value is None:
        return _utc_now()
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _clean_text(value: str | None, *, fallback: str, max_length: int) -> str:
    cleaned = " ".join(str(value or "").split()).strip()
    if not cleaned:
        return fallback
    return cleaned[:max_length]


def _clean_optional_text(value: str | None, *, max_length: int) -> str | None:
    cleaned = " ".join(str(value or "").split()).strip()
    if not cleaned:
        return None
    return cleaned[:max_length]


def _clean_dimension(value: str | None, *, fallback: str) -> str:
    cleaned = _clean_text(value, fallback=fallback, max_length=128)
    cleaned = _DIMENSION_SANITIZE_RE.sub("_", cleaned).strip("_")
    return cleaned or fallback


def _sanitize_metadata(metadata: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(metadata, dict):
        return {}

    sanitized: dict[str, Any] = {}
    for raw_key, raw_value in list(metadata.items())[:12]:
        key = _clean_text(str(raw_key), fallback="key", max_length=40)
        if isinstance(raw_value, (str, int, float, bool)) or raw_value is None:
            sanitized[key] = raw_value
        else:
            sanitized[key] = _clean_text(str(raw_value), fallback="", max_length=200)
    return sanitized


@dataclass(frozen=True)
class EngagementEvent:
    event_name: str
    page_path: str
    route_group: str
    session_id: str
    occurred_at: datetime
    company_slug: str | None = None
    referrer: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def normalized(self) -> "EngagementEvent":
        return EngagementEvent(
            event_name=_clean_text(self.event_name, fallback="unknown_event", max_length=64),
            page_path=_clean_text(self.page_path, fallback="/", max_length=256),
            route_group=_clean_text(self.route_group, fallback="/", max_length=128),
            session_id=_clean_text(self.session_id, fallback="anonymous", max_length=128),
            occurred_at=_coerce_timestamp(self.occurred_at),
            company_slug=_clean_optional_text(self.company_slug, max_length=80),
            referrer=_clean_optional_text(self.referrer, max_length=256),
            metadata=_sanitize_metadata(self.metadata),
        )


class EngagementTracker:
    """Emit engagement signals to logs and CloudWatch metrics."""

    def __init__(
        self,
        *,
        aws_region: str | None,
        namespace: str | None,
        environment: str | None,
        metrics_enabled: bool = True,
    ) -> None:
        self.aws_region = (aws_region or "").strip() or _DEFAULT_AWS_REGION
        self.namespace = (namespace or "").strip() or _DEFAULT_NAMESPACE
        self.environment = (environment or "").strip() or _DEFAULT_ENVIRONMENT
        self.metrics_enabled = metrics_enabled
        self._cloudwatch_client: Any | None = None

    @classmethod
    def from_env(cls) -> "EngagementTracker":
        environment = (
            os.getenv("APP_ENVIRONMENT")
            or os.getenv("ENVIRONMENT")
            or os.getenv("NODE_ENV")
            or _DEFAULT_ENVIRONMENT
        )
        raw_metrics_flag = os.getenv("ENGAGEMENT_METRICS_ENABLED")
        if raw_metrics_flag is None:
            metrics_enabled = environment.lower() not in {"local", "development", "dev"}
        else:
            metrics_flag = str(raw_metrics_flag).strip().lower()
            metrics_enabled = metrics_flag not in {"0", "false", "no", "off"}
        return cls(
            aws_region=os.getenv("AWS_REGION", _DEFAULT_AWS_REGION),
            namespace=os.getenv("ENGAGEMENT_METRICS_NAMESPACE", _DEFAULT_NAMESPACE),
            environment=environment,
            metrics_enabled=metrics_enabled,
        )

    def track(self, event: EngagementEvent) -> None:
        normalized = event.normalized()
        received_at = _utc_now()
        record = {
            "analytics_type": "engagement",
            "environment": self.environment,
            "event_name": normalized.event_name,
            "page_path": normalized.page_path,
            "route_group": normalized.route_group,
            "company_slug": normalized.company_slug,
            "session_id": normalized.session_id,
            "referrer": normalized.referrer,
            "occurred_at": normalized.occurred_at.isoformat(),
            "received_at": received_at.isoformat(),
            "metadata": normalized.metadata,
        }
        logger.info("ENGAGEMENT %s", json.dumps(record, separators=(",", ":"), sort_keys=True))
        if not self.metrics_enabled:
            return

        try:
            self._put_metric(normalized)
        except Exception:
            logger.warning(
                "Engagement CloudWatch metric publish failed for event=%s route=%s",
                normalized.event_name,
                normalized.route_group,
                exc_info=True,
            )

    def _put_metric(self, event: EngagementEvent) -> None:
        client = self._get_cloudwatch_client()
        client.put_metric_data(
            Namespace=self.namespace,
            MetricData=[
                {
                    "MetricName": "EventCount",
                    "Timestamp": event.occurred_at,
                    "Unit": "Count",
                    "Value": 1.0,
                    "Dimensions": [
                        {"Name": "Environment", "Value": _clean_dimension(self.environment, fallback="unknown")},
                        {"Name": "EventName", "Value": _clean_dimension(event.event_name, fallback="unknown_event")},
                        {"Name": "RouteGroup", "Value": _clean_dimension(event.route_group, fallback="unknown_route")},
                    ],
                }
            ],
        )

    def _get_cloudwatch_client(self) -> Any:
        if self._cloudwatch_client is None:
            boto3 = importlib.import_module("boto3")
            self._cloudwatch_client = boto3.client("cloudwatch", region_name=self.aws_region)
        return self._cloudwatch_client
