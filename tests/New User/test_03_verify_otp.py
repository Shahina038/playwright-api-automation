"""
New User Registration Flow - Step 3: Verify OTP
"""
import pytest
import logging
import time
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.new_user
class TestVerifyOTP:
    
    def test_verify_otp(self, api_context: APIRequestContext, test_data: dict):
        """Verify OTP and get user access token"""
        logger.info("========== 🚀 NEW USER: Verify OTP ==========")
        
        time.sleep(2)
        
        headers = {
            "Isguest": "true",
            "Token": test_data["access_token"],
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        payload = {
            "phone_number": test_data["mobile_number"],
            "country_code": test_data["country_code"],
            "otp": test_data["otp"]
        }
        
        response = api_context.post("/api/1.0/auth/verify-otp", data=payload, headers=headers)
        
        # Assertions
        assert response.status in [200, 201], f"Expected 200/201, got {response.status}"
        
        response_data = response.json()
        assert response_data["status"] is True
        assert response_data["status_message"] == "OTP Verified successfully"
        
        # Validate UserDetails
        assert "UserDetails" in response_data["data"]
        user_details = response_data["data"]["UserDetails"]
        assert "first_name" in user_details
        assert "last_name" in user_details
        assert "email" in user_details
        
        # Validate tokens
        assert "AccessToken" in response_data["data"]
        assert "RefreshToken" in response_data["data"]
        assert response_data["data"]["AccessToken"], "AccessToken should not be empty"
        
        # Store user access token
        test_data["user_access_token"] = response_data["data"]["AccessToken"]
        
        logger.info(f"✅ OTP verified successfully")
        logger.info(f"   User token: {test_data['user_access_token'][:20]}...")
    
    # def test_verify_otp_with_wrong_otp(self, api_context: APIRequestContext, test_data: dict):
    #     """Negative test: Verify with wrong OTP"""
    #     logger.info("========== 🚀 NEW USER: Verify Wrong OTP (Negative) ==========")
        
    #     headers = {
    #         "Isguest": "true",
    #         "Token": test_data["new_user_guest_token"],
    #         "fleet_prefix": "presto_tnc",
    #         "fleet_region": "norcal"
    #     }
        
    #     payload = {
    #         "phone_number": "9876543210",
    #         "country_code": "+91",
    #         "otp": "9999"  # Wrong OTP
    #     }
        
    #     response = api_context.post("/api/1.0/auth/verify-otp", data=payload, headers=headers)
        
    #     # Should return error
    #     assert response.status in [400, 401, 422], f"Expected error status, got {response.status}"
        
    #     response_data = response.json()
    #     assert response_data["status"] is False
        
    #     logger.info("✅ Validation working: Wrong OTP rejected")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])