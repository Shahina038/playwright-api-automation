"""
New User Registration Flow - Step 6: Get Home
"""
import pytest
import logging
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.new_user
class TestHome:
    
    def test_get_home(self, api_context: APIRequestContext, test_data: dict):
        """Get home page data for registered user"""
        logger.info("========== 🚀 NEW USER: Get Home ==========")
        
        headers = {
            "Token": test_data["user_access_token"],
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.1/home?skipsubscriptions=true", headers=headers)
        
        assert response.status == 200
        response_data = response.json()
        assert response_data["status"] is True
        
        data = response_data["data"]
        
        # Validate user_account
        assert "user_account" in data
        user_account = data["user_account"]
        assert user_account["first_name"] == "John"
        assert user_account["phone_number"] == "8078297740"
        
        # Validate user_vehicle
        # assert "user_vehicle" in data
        # user_vehicle = data["user_vehicle"]
        # assert user_vehicle["make"] == test_data["vehicle_make"]
        # assert user_vehicle["model"] == test_data["vehicle_model"]
        
        # Validate regions
        assert "regions" in data
        assert isinstance(data["regions"], list)
        
        # Validate features
        assert "features" in data
        assert isinstance(data["features"], list)
        
        logger.info(f"✅ Home data retrieved")
        logger.info(f"   User: {user_account['first_name']}")
        # logger.info(f"   Vehicle: {user_vehicle['make']} {user_vehicle['model']}")
        # logger.info(f"   Regions: {len(data['regions'])}")
    
    def test_validate_home_structure(self, api_context: APIRequestContext, test_data: dict):
        """Validate complete home response structure"""
        logger.info("========== 🚀 NEW USER: Validate Home Structure ==========")
        
        headers = {
            "Token": test_data["user_access_token"],
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.1/home?skipsubscriptions=true", headers=headers)
        data = response.json()["data"]
        
        # Validate all major sections
        required_sections = [
            "user_account", "user_vehicle", "regions",
            "features", "outages", "charging_tags_list",
            "pending_charge", "fleet_config"
        ]
        
        for section in required_sections:
            assert section in data, f"Missing section: {section}"
        
        # Validate user_account fields
        user_account = data["user_account"]
        user_fields = ["id", "first_name", "phone_number", "email", "referral_code"]
        for field in user_fields:
            assert field in user_account, f"Missing user field: {field}"
        
        # Validate referral_details
        assert "referral_details" in user_account
        referral = user_account["referral_details"]
        referral_fields = [
            "total_completed_sessions_count",
            "earned_referrals_count",
            "pending_credits",
            "is_get_applicable"
        ]
        for field in referral_fields:
            assert field in referral, f"Missing referral field: {field}"
        
        logger.info("✅ All home structure validated")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])