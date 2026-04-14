from celery import shared_task
from django.utils import timezone
from .models import Subscriptions
import logging

logger = logging.getLogger(__name__)

@shared_task
def check_subscription_renewals():
    """
    Check for expired subscriptions and handle renewals or deactivations.
    """
    now = timezone.now()
    
    # Find active subscriptions that have expired
    expired_subscriptions = Subscriptions.objects.filter(
        active=True,
        end__lt=now
    )
    
    count = expired_subscriptions.count()
    if count > 0:
        logger.info(f"Checking {count} expired subscriptions")
        
        for sub in expired_subscriptions:
            if sub.auto_renew:
                # Logic for auto-renewal could go here (e.g., charge Stripe)
                # For now, we'll just log it or renew if it's a simple type
                logger.info(f"Subscription for {sub.company} is set to auto-renew. (Manual implementation needed for Stripe charging)")
                # If we were to auto-renew manually:
                # sub.start = now
                # sub.end = None # Will be auto-calculated in save()
                # sub.save()
            else:
                sub.active = False
                sub.save(update_fields=['active'])
                logger.info(f"Deactivated expired subscription for {sub.company}")
                
    return f"Processed {count} expired subscriptions"
