"""
New User Registration Flow - Step 4: Register User
"""
import pytest
import logging
import time
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.new_user
class TestRegisterUser:
    
    def test_register_user(self, api_context: APIRequestContext, test_data: dict):
        """Register new user profile"""
        logger.info("========== 🚀 NEW USER: Register User ==========")
        
        time.sleep(5)  # Wait before registration
        
        headers = {
            "Token": test_data["user_access_token"],
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        # Generate unique email
        timestamp = int(time.time())
        payload = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@gmail.com",
            "fleet_identifier": "presto_tnc_norcal",
            "opt_in": False,
            "referred_by_code": None
        }
        
        response = api_context.post("/api/1.0/users", data=payload, headers=headers)
        
        # Assertions
        assert response.status == 201, f"Expected 201, got {response.status}"
        
        response_data = response.json()
        assert response_data["status_message"] == "User Profile created successfully!"
        
        user_data = response_data["data"]
        
        # Validate user ID
        assert "id" in user_data
        assert len(user_data["id"]) == 36, "User ID should be UUID format"
        
        # Validate name
        assert user_data["first_name"] == "John"
        assert user_data["last_name"] == "Doe"
        
        # Validate referral code
        assert "referral_code" in user_data
        assert isinstance(user_data["referral_code"], str)
        
        # Validate opt_in
        assert "offers_opt_in" in user_data
        assert isinstance(user_data["offers_opt_in"], bool)
        
        # Store user data
        test_data["user_id"] = user_data["id"]
        test_data["user_first_name"] = user_data["first_name"]
        test_data["referral_code"] = user_data["referral_code"]
        
        logger.info(f"✅ User registered successfully")
        logger.info(f"   User ID: {user_data['id']}")
        logger.info(f"   Name: {user_data['first_name']} {user_data['last_name']}")
        logger.info(f"   Referral Code: {user_data['referral_code']}")
    
    # def test_register_user_with_invalid_name(self, api_context: APIRequestContext, test_data: dict):
    #     """Negative test: Register with invalid name (numbers)"""
    #     logger.info("========== 🚀 NEW USER: Register with Invalid Name (Negative) ==========")
        
    #     headers = {
    #         "Token": test_data["new_user_access_token"],
    #         "fleet_prefix": "presto_tnc",
    #         "fleet_region": "norcal"
    #     }
        
    #     payload = {
    #         "first_name": "12345",  # Invalid - numbers
    #         "last_name": "Test",
    #         "email": f"test+{int(time.time())}@example.com",
    #         "opt_in": False
    #     }
        
    #     response = api_context.post("/api/1.0/users", data=payload, headers=headers)
        
    #     # Should return validation error
    #     assert response.status == 400, f"Expected 400, got {response.status}"
        
    #     response_data = response.json()
    #     assert response_data["status_message"] == "profile not valid"
        
    #     logger.info("✅ Validation working: Invalid name rejected")
    
    # def test_register_user_with_invalid_email(self, api_context: APIRequestContext, test_data: dict):
    #     """Negative test: Register with invalid email"""
    #     logger.info("========== 🚀 NEW USER: Register with Invalid Email (Negative) ==========")
        
    #     headers = {
    #         "Token": test_data["new_user_access_token"],
    #         "fleet_prefix": "presto_tnc",
    #         "fleet_region": "norcal"
    #     }
        
    #     payload = {
    #         "first_name": "Test",
    #         "last_name": "User",
    #         "email": "invalid-email",  # Invalid email format
    #         "opt_in": False
    #     }
        
    #     response = api_context.post("/api/1.0/users", data=payload, headers=headers)
        
    #     # Should return validation error
    #     assert response.status == 400, f"Expected 400, got {response.status}"
        
    #     response_data = response.json()
    #     assert response_data["status_message"] == "profile not valid"
        
    #     logger.info("✅ Validation working: Invalid email rejected")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])