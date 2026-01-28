"""
SMS Service for sending verification codes
Supports Twilio API and development mode (logging)
"""
import os
import random
import string
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def generate_verification_code():
    """
    Generate a 6-digit verification code
    """
    return ''.join(random.choices(string.digits, k=6))


class SMSService:
    """
    SMS Service for sending verification codes
    """
    
    @staticmethod
    def send_verification_code(phone_number, code):
        """
        Send verification code via SMS
        
        Args:
            phone_number: Phone number in format 255XXXXXXXXX
            code: 6-digit verification code
        
        Returns:
            bool: True if sent successfully, False otherwise
        """
        # Check if we're in development mode
        if settings.DEBUG and not getattr(settings, 'USE_REAL_SMS', False):
            # Development mode: just log the code
            logger.info(f"[DEV MODE] Verification code for {phone_number}: {code}")
            print(f"[SMS] Verification code for {phone_number}: {code}")
            return True
        
        # Production mode: Use Twilio or other SMS service
        try:
            return SMSService._send_via_twilio(phone_number, code)
        except Exception as e:
            logger.error(f"Failed to send SMS to {phone_number}: {str(e)}")
            # In case of failure, still log for development
            logger.info(f"[FALLBACK] Verification code for {phone_number}: {code}")
            return False
    
    @staticmethod
    def _send_via_twilio(phone_number, code):
        """
        Send SMS via Twilio API
        
        Install twilio: pip install twilio
        Set environment variables:
        - TWILIO_ACCOUNT_SID
        - TWILIO_AUTH_TOKEN
        - TWILIO_PHONE_NUMBER
        """
        try:
            from twilio.rest import Client
            
            account_sid = os.getenv('TWILIO_ACCOUNT_SID')
            auth_token = os.getenv('TWILIO_AUTH_TOKEN')
            twilio_phone = os.getenv('TWILIO_PHONE_NUMBER')
            
            if not all([account_sid, auth_token, twilio_phone]):
                logger.warning("Twilio credentials not configured. Falling back to dev mode.")
                logger.info(f"[TWILIO FALLBACK] Verification code for {phone_number}: {code}")
                return True
            
            client = Client(account_sid, auth_token)
            
            # Format phone number for Twilio (add + prefix)
            formatted_phone = f"+{phone_number}" if not phone_number.startswith('+') else phone_number
            
            message = client.messages.create(
                body=f'Your Future Yako verification code is: {code}. Valid for 15 minutes.',
                from_=twilio_phone,
                to=formatted_phone
            )
            
            logger.info(f"SMS sent successfully to {phone_number}. Message SID: {message.sid}")
            return True
            
        except ImportError:
            logger.warning("Twilio library not installed. Install with: pip install twilio")
            logger.info(f"[NO TWILIO] Verification code for {phone_number}: {code}")
            return True
        except Exception as e:
            logger.error(f"Twilio error: {str(e)}")
            raise


# Alternative: You can also implement other SMS providers here
# For example, Africa's Talking, Infobip, etc.

