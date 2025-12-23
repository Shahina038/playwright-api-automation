"""
Test: Create Guest User
"""
import pytest
import logging
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.smoke
@pytest.mark.auth
class TestCreateGuestUser:
    
    def test_create_guest_user_success(self, api_context: APIRequestContext, test_data: dict):
        """Create guest user and get access token"""
        logger.info("========== 🚀 TEST: Create Guest User ==========")
        
        payload = {
            "fcm": test_data["fcm"],
            "device_name": test_data["device_name"],
            "device_os": test_data["device_os"],
            "device_os_version": test_data["device_os_version"]
        }
        
        response = api_context.post("/api/1.0/auth/guest", data=payload)
        
        # Assertions
        assert response.status == 201, f"Expected 201, got {response.status}"
        
        response_data = response.json()
        assert response_data["status"] is True
        assert "access_token" in response_data["data"]
        assert response_data["data"]["access_token"]
        assert response_data["data"]["refresh_token"]
        
        # Store token for next tests
        test_data["access_token"] = response_data["data"]["access_token"]
        logger.info(f"✅ Guest user created. Token: {test_data['access_token'][:20]}...")