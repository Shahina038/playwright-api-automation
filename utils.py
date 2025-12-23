"""
Simple utility functions for API tests
"""

import string
import random
import logging

logger = logging.getLogger(__name__)


def generate_fcm_token(length=20):
    """Generate random FCM token"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def generate_phone_number():
    """Generate random US phone number"""
    area = random.randint(200, 999)
    exchange = random.randint(200, 999)
    number = random.randint(1000, 9999)
    return f"{area}{exchange}{number}"


def mask_token(token, visible=4):
    """Mask sensitive token for logging"""
    if not token or len(token) <= visible:
        return "*" * len(token) if token else ""
    return token[:visible] + "*" * (len(token) - visible)


def log_response(response_data, title="Response"):
    """Log API response nicely"""
    logger.info(f"\n{'='*60}")
    logger.info(f"{title}")
    logger.info(f"{'='*60}")
    logger.info(response_data)
    logger.info(f"{'='*60}\n")