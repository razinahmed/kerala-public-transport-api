"""Schedule alert and notification service."""

from datetime import datetime, timezone
from typing import Optional


class NotificationService:
    """
    Manages schedule alerts and notifications for transport services.

    Provides functionality to subscribe to route alerts, delay notifications,
    and service cancellation updates.
    """

    def __init__(self):
        self._subscriptions: dict[str, list[dict]] = {}
        self._alerts: list[dict] = []

    def subscribe(
        self,
        user_id: str,
        route_id: str,
        alert_type: str = "delay",
        channel: str = "push",
    ) -> dict:
        """
        Subscribe a user to alerts for a specific route.

        Args:
            user_id: Unique user identifier.
            route_id: Route to monitor.
            alert_type: Type of alert - delay, cancellation, all.
            channel: Notification channel - push, email, sms.

        Returns:
            Subscription confirmation.
        """
        subscription = {
            "user_id": user_id,
            "route_id": route_id,
            "alert_type": alert_type,
            "channel": channel,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "is_active": True,
        }

        if user_id not in self._subscriptions:
            self._subscriptions[user_id] = []
        self._subscriptions[user_id].append(subscription)

        return {
            "status": "subscribed",
            "subscription": subscription,
        }

    def unsubscribe(self, user_id: str, route_id: str) -> dict:
        """Remove a user's subscription for a route."""
        if user_id in self._subscriptions:
            self._subscriptions[user_id] = [
                s for s in self._subscriptions[user_id]
                if s["route_id"] != route_id
            ]
            return {"status": "unsubscribed", "route_id": route_id}
        return {"status": "not_found"}

    def get_subscriptions(self, user_id: str) -> list[dict]:
        """Get all active subscriptions for a user."""
        return self._subscriptions.get(user_id, [])

    def create_alert(
        self,
        route_id: str,
        alert_type: str,
        message: str,
        severity: str = "info",
        affected_services: Optional[list[str]] = None,
    ) -> dict:
        """
        Create a new alert for a route.

        Args:
            route_id: Affected route.
            alert_type: Type - delay, cancellation, diversion, weather.
            message: Human-readable alert message.
            severity: Alert severity - info, warning, critical.
            affected_services: List of affected service numbers.

        Returns:
            Created alert record.
        """
        alert = {
            "id": len(self._alerts) + 1,
            "route_id": route_id,
            "alert_type": alert_type,
            "message": message,
            "severity": severity,
            "affected_services": affected_services or [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "is_active": True,
        }
        self._alerts.append(alert)

        # Notify subscribers
        notified = self._notify_subscribers(route_id, alert)
        alert["subscribers_notified"] = notified

        return alert

    def get_active_alerts(self, route_id: Optional[str] = None) -> list[dict]:
        """Get all active alerts, optionally filtered by route."""
        alerts = [a for a in self._alerts if a["is_active"]]
        if route_id:
            alerts = [a for a in alerts if a["route_id"] == route_id]
        return alerts

    def _notify_subscribers(self, route_id: str, alert: dict) -> int:
        """Send notifications to all subscribers of a route."""
        count = 0
        for user_id, subs in self._subscriptions.items():
            for sub in subs:
                if sub["route_id"] == route_id and sub["is_active"]:
                    if sub["alert_type"] == "all" or sub["alert_type"] == alert["alert_type"]:
                        # In production, dispatch via push/email/sms
                        count += 1
        return count


# Singleton instance
notification_service = NotificationService()
