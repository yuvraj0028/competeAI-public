from celery import shared_task
from slack_bot.services.notification_service import SlackNotificationService


@shared_task(bind=True, max_retries=3, soft_time_limit=60, queue="notify")
def notify_signal_alert(self, signal_data: dict):
    try:
        service = SlackNotificationService()
        service.send_notification("signal", signal_data)
    except Exception as exc:
        self.retry(exc=exc, countdown=30)


@shared_task(bind=True, max_retries=3, soft_time_limit=120, queue="notify")
def notify_digest(self, digest_data: dict):
    try:
        service = SlackNotificationService()
        service.send_notification("digest", digest_data)
    except Exception as exc:
        self.retry(exc=exc, countdown=30)


@shared_task(bind=True, max_retries=3, soft_time_limit=60, queue="notify")
def notify_prediction(self, prediction_data: dict):
    try:
        service = SlackNotificationService()
        service.send_notification("prediction", prediction_data)
    except Exception as exc:
        self.retry(exc=exc, countdown=30)


@shared_task(bind=True, max_retries=3, soft_time_limit=60, queue="notify")
def notify_win_loss_insight(self, insight_data: dict):
    try:
        service = SlackNotificationService()
        service.send_notification("win_loss", insight_data)
    except Exception as exc:
        self.retry(exc=exc, countdown=30)
