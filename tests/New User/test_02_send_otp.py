"""
New User Registration Flow - Step 2: Send OTP
"""
import pytest
import logging
import time
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.new_user
class TestSendOTP:
    
    def test_send_otp(self, api_context: APIRequestContext, test_data: dict):
        """Send OTP to phone number"""
        logger.info("========== 🚀 NEW USER: Send OTP ==========")
        
        time.sleep(2)  # Wait as per collection
        
        headers = {
            "Isguest": "true",
            "Token": test_data["access_token"],
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        payload = {
            "phone_number": test_data["mobile_number"],
            "country_code": test_data["country_code"]
        }
        
        response = api_context.post("/api/1.0/auth", data=payload, headers=headers)
        
        # Assertions
        assert response.status in [200, 201], f"Expected 200/201, got {response.status}"
        
        response_data = response.json()
        assert response_data["status"] is True
        assert "data" in response_data
        assert "isProfileSet" in response_data["data"]
        assert isinstance(response_data["data"]["isProfileSet"], bool)
        
        logger.info(f"✅ OTP sent successfully")
        logger.info(f"   Phone: +91-9876543210")
        logger.info(f"   Profile Set: {response_data['data']['isProfileSet']}")
    
    # def test_send_otp_without_phone(self, api_context: APIRequestContext, test_data: dict):
    #     """Negative test: Send OTP without phone number"""
    #     logger.info("========== 🚀 NEW USER: Send OTP Without Phone (Negative) ==========")
        
    #     headers = {
    #         "Isguest": "true",
    #         "Token": test_data["new_user_guest_token"],
    #         "fleet_prefix": "presto_tnc",
    #         "fleet_region": "norcal"
    #     }
        
    #     payload = {
    #         "country_code": "+91"
    #     }
        
    #     response = api_context.post("/api/1.0/auth", data=payload, headers=headers)
        
    #     # Should return error
    #     assert response.status in [400, 422], f"Expected error status, got {response.status}"
        
    #     logger.info("✅ Validation working: Missing phone number rejected")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])