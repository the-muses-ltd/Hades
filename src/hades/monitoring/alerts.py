"""Alert rules and notification triggers for monitoring."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

import structlog

logger = structlog.get_logger(__name__)


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertChannel(str, Enum):
    LOG = "log"
    SLACK = "slack"
    EMAIL = "email"
    WEBHOOK = "webhook"


@dataclass
class AlertRule:
    """Defines an alert rule for monitoring."""

    name: str
    metric: str
    condition: str  # "gt", "lt", "gte", "lte", "eq"
    threshold: float
    severity: AlertSeverity = AlertSeverity.WARNING
    channels: list[AlertChannel] = field(default_factory=lambda: [AlertChannel.LOG])
    message_template: str = "Alert: {name} - {metric} is {value} (threshold: {threshold})"
    cooldown_minutes: int = 30


@dataclass
class Alert:
    """An individual alert instance."""

    rule: AlertRule
    metric_value: float
    triggered: bool
    message: str
    metadata: dict[str, Any] = field(default_factory=dict)


class AlertManager:
    """Evaluates alert rules and dispatches notifications."""

    def __init__(self, rules: Optional[list[AlertRule]] = None) -> None:
        self.rules = rules or []

    def add_rule(self, rule: AlertRule) -> None:
        self.rules.append(rule)

    def evaluate(self, metrics: dict[str, float]) -> list[Alert]:
        """Evaluate all rules against current metrics.

        Args:
            metrics: Dictionary of metric name -> current value.

        Returns:
            List of triggered alerts.
        """
        alerts: list[Alert] = []

        for rule in self.rules:
            if rule.metric not in metrics:
                continue

            value = metrics[rule.metric]
            triggered = self._check_condition(value, rule.condition, rule.threshold)

            message = rule.message_template.format(
                name=rule.name,
                metric=rule.metric,
                value=value,
                threshold=rule.threshold,
            )

            alert = Alert(
                rule=rule,
                metric_value=value,
                triggered=triggered,
                message=message,
            )
            alerts.append(alert)

            if triggered:
                self._dispatch(alert)

        return alerts

    def _check_condition(
        self, value: float, condition: str, threshold: float
    ) -> bool:
        conditions = {
            "gt": value > threshold,
            "lt": value < threshold,
            "gte": value >= threshold,
            "lte": value <= threshold,
            "eq": value == threshold,
        }
        return conditions.get(condition, False)

    def _dispatch(self, alert: Alert) -> None:
        """Dispatch alert to configured channels."""
        for channel in alert.rule.channels:
            if channel == AlertChannel.LOG:
                logger.warning(
                    "alert_triggered",
                    alert_name=alert.rule.name,
                    severity=alert.rule.severity.value,
                    message=alert.message,
                    metric_value=alert.metric_value,
                )
            elif channel == AlertChannel.SLACK:
                self._send_slack(alert)
            elif channel == AlertChannel.EMAIL:
                self._send_email(alert)
            elif channel == AlertChannel.WEBHOOK:
                self._send_webhook(alert)

    def _send_slack(self, alert: Alert) -> None:
        """Send alert to Slack (placeholder for Slack webhook integration)."""
        logger.info("slack_alert_sent", message=alert.message)

    def _send_email(self, alert: Alert) -> None:
        """Send alert via email (placeholder for email integration)."""
        logger.info("email_alert_sent", message=alert.message)

    def _send_webhook(self, alert: Alert) -> None:
        """Send alert to a webhook (placeholder for webhook integration)."""
        logger.info("webhook_alert_sent", message=alert.message)


def get_default_mlops_rules() -> list[AlertRule]:
    """Get default alert rules for MLOps monitoring."""
    return [
        AlertRule(
            name="High Model Latency",
            metric="model_latency_p99_ms",
            condition="gt",
            threshold=500,
            severity=AlertSeverity.WARNING,
        ),
        AlertRule(
            name="Model Error Rate",
            metric="model_error_rate",
            condition="gt",
            threshold=0.05,
            severity=AlertSeverity.CRITICAL,
        ),
        AlertRule(
            name="Data Drift Detected",
            metric="max_psi_score",
            condition="gt",
            threshold=0.2,
            severity=AlertSeverity.WARNING,
        ),
        AlertRule(
            name="Accuracy Drop",
            metric="accuracy_drop",
            condition="gt",
            threshold=0.05,
            severity=AlertSeverity.CRITICAL,
        ),
    ]
