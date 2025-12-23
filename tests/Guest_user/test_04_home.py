"""
Test: Home API for Guest User (API 2.2)
Endpoint: GET /api/2.2/home
"""
import pytest
import re
import logging
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.smoke
@pytest.mark.guest_user
@pytest.mark.home
class TestHomeGuestUser:
    
    def test_get_home_guest_user_success(self, api_context: APIRequestContext, test_data: dict):
        """Test home API for guest user - basic structure validation"""
        logger.info("========== 🚀 TEST: Get Home for Guest User ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        
        # Validate status code
        assert response.status == 200, f"Expected 200, got {response.status}"
        
        response_data = response.json()
        assert response_data["status"] is True
        assert "data" in response_data
        
        # Store response for other tests
        test_data["home_response"] = response_data["data"]
        
        logger.info("✅ Home API responded successfully")
    
    def test_validate_user_section(self, api_context: APIRequestContext, test_data: dict):
        """Validate user section is null for guest user"""
        logger.info("========== 🚀 TEST: Validate User Section (Guest) ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        # User data should be null for guest users
        user_fields = {
            "user_account": None,
            "user_subscription": None,
            "user_vehicle": None
        }
        
        for field, expected_value in user_fields.items():
            assert field in data, f"Missing field: {field}"
            assert data[field] == expected_value, f"{field} should be {expected_value} for guest user"
            logger.info(f"✅ {field}: {data[field]} (expected: {expected_value})")
        
        logger.info("✅ User section validation passed")
    
    def test_validate_regions(self, api_context: APIRequestContext, test_data: dict):
        """Validate regions array structure and content"""
        logger.info("========== 🚀 TEST: Validate Regions ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        # Validate regions array exists
        assert "regions" in data
        regions = data["regions"]
        assert isinstance(regions, list), "regions should be an array"
        assert len(regions) > 0, "regions array should not be empty"
        
        # UUID regex pattern
        uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        
        # Validate each region has required fields
        for region in regions:
            assert "id" in region, "Region should have 'id' field"
            assert "name" in region, "Region should have 'name' field"
            assert region["id"], f"Region ID should not be empty for {region.get('name')}"
            
            # Validate UUID format
            assert re.match(uuid_pattern, region["id"], re.IGNORECASE), \
                f"Region ID '{region['id']}' is not a valid UUID"
        
        # Expected region names
        expected_regions = {
            "Oregon",
            "Washington",
            "NorCal: SF Bay Area",
            "SoCal: LA Metro & San Diego",
            "Florida",
            "Georgia",
            "Arizona",
            "Colorado",
            "Nevada",
            "Texas"
        }
        
        actual_region_names = {region["name"] for region in regions}
        
        # Check if all expected regions exist
        for expected_name in expected_regions:
            assert expected_name in actual_region_names, \
                f"Expected region '{expected_name}' not found in response"
        
        logger.info(f"✅ Validated {len(regions)} regions")
        logger.info(f"   Regions: {', '.join(actual_region_names)}")
    
    def test_validate_connectors(self, api_context: APIRequestContext, test_data: dict):
        """Validate connector information"""
        logger.info("========== 🚀 TEST: Validate Connectors ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "connectors_info" in data
        connectors = data["connectors_info"]
        assert isinstance(connectors, list), "connectors_info should be an array"
        
        # Expected connector data
        expected_connectors = [
            {
                "name": "CCS",
                "description": "for most vehicles; compatible with Tesla CCS adapter"
            },
            {
                "name": "Tesla",
                "description": "only for Tesla vehicles"
            },
            {
                "name": "CHAdeMO",
                "description": "only for Nissan LEAF"
            }
        ]
        
        # Validate each connector
        for i, expected in enumerate(expected_connectors):
            assert i < len(connectors), f"Expected connector at index {i} not found"
            connector = connectors[i]
            
            assert connector["name"] == expected["name"], \
                f"Connector name mismatch at index {i}: expected '{expected['name']}', got '{connector['name']}'"
            
            assert connector["description"] == expected["description"], \
                f"Connector description mismatch for {expected['name']}"
        
        logger.info(f"✅ Validated {len(connectors)} connectors")
        for connector in connectors:
            logger.info(f"   - {connector['name']}: {connector['description']}")
    
    def test_validate_station_issues(self, api_context: APIRequestContext, test_data: dict):
        """Validate station issue list"""
        logger.info("========== 🚀 TEST: Validate Station Issues ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "issue_list" in data
        assert "station_issue_list" in data["issue_list"]
        
        station_issues = data["issue_list"]["station_issue_list"]
        assert isinstance(station_issues, list), "station_issue_list should be an array"
        
        # Expected station issues
        expected_station_issues = {
            "Access Blocked",
            "Damaged Connector",
            "Error message on display",
            "Display Switched off",
            "Charger buttons unresponsive",
            "Unable to start charging",
            "Slow charging speed",
            "Station is working now",
            "Other"
        }
        
        # Validate each station issue
        for issue in station_issues:
            assert "title_en" in issue, "Station issue should have 'title_en' field"
            assert isinstance(issue["title_en"], str), "title_en should be a string"
            assert issue["title_en"] in expected_station_issues, \
                f"Unexpected station issue: '{issue['title_en']}'"
        
        # Check if all expected issues exist
        actual_issues = {issue["title_en"] for issue in station_issues}
        missing_issues = expected_station_issues - actual_issues
        
        if missing_issues:
            logger.warning(f"⚠️  Missing station issues: {missing_issues}")
        
        logger.info(f"✅ Validated {len(station_issues)} station issues")
    
    def test_validate_connector_issues(self, api_context: APIRequestContext, test_data: dict):
        """Validate connector issue list"""
        logger.info("========== 🚀 TEST: Validate Connector Issues ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "issue_list" in data
        assert "connector_issue_list" in data["issue_list"]
        
        connector_issues = data["issue_list"]["connector_issue_list"]
        assert isinstance(connector_issues, list), "connector_issue_list should be an array"
        
        # Expected connector issues
        expected_connector_issues = {
            "Access Blocked",
            "Damaged connector",
            "Error message on display",
            "Display switched off",
            "Charger buttons responsive",
            "Charger is working now",
            "Other"
        }
        
        # Validate each connector issue
        for issue in connector_issues:
            assert "title_en" in issue, "Connector issue should have 'title_en' field"
            assert isinstance(issue["title_en"], str), "title_en should be a string"
            assert issue["title_en"] in expected_connector_issues, \
                f"Unexpected connector issue: '{issue['title_en']}'"
        
        logger.info(f"✅ Validated {len(connector_issues)} connector issues")
    
    def test_validate_features(self, api_context: APIRequestContext, test_data: dict):
        """Validate features array"""
        logger.info("========== 🚀 TEST: Validate Features ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "features" in data
        features = data["features"]
        assert isinstance(features, list), "features should be an array"
        assert len(features) > 0, "features array should not be empty"
        
        # Expected features
        expected_features = {
            "pendingCharges",
            "idlingFee",
            "predict_reliability",
            "pricing_engine",
            "location_validation_enabled"
        }
        
        # Validate feature structure
        actual_feature_names = set()
        for feature in features:
            assert "name" in feature, "Feature should have 'name' field"
            assert "code" in feature, "Feature should have 'code' field"
            assert "enabled" in feature, "Feature should have 'enabled' field"
            
            assert isinstance(feature["name"], str), "name should be a string"
            assert isinstance(feature["code"], str), "code should be a string"
            assert isinstance(feature["enabled"], bool), "enabled should be a boolean"
            
            actual_feature_names.add(feature["name"])
        
        # Check for missing expected features
        missing_features = expected_features - actual_feature_names
        if missing_features:
            logger.warning(f"⚠️  Missing expected features: {missing_features}")
        
        # Check for unexpected features
        unknown_features = actual_feature_names - expected_features
        if unknown_features:
            logger.warning(f"⚠️  New unexpected features: {unknown_features}")
        
        logger.info(f"✅ Validated {len(features)} features")
        for feature in features:
            logger.info(f"   - {feature['name']}: {feature['enabled']}")
    
    def test_validate_fleet_config(self, api_context: APIRequestContext, test_data: dict):
        """Validate fleet configuration"""
        logger.info("========== 🚀 TEST: Validate Fleet Config ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "fleet_config" in data
        fleet_config = data["fleet_config"]
        
        # Validate uber config
        assert "uber" in fleet_config, "fleet_config should have 'uber' field"
        uber_config = fleet_config["uber"]
        
        # Validate uber_blue
        assert "uber_blue" in uber_config, "uber config should have 'uber_blue'"
        assert "icon_url" in uber_config["uber_blue"], "uber_blue should have 'icon_url'"
        
        uber_blue_url = uber_config["uber_blue"]["icon_url"]
        assert isinstance(uber_blue_url, str), "icon_url should be a string"
        assert self._is_valid_url(uber_blue_url), f"Invalid URL: {uber_blue_url}"
        
        # Validate uber_gdp
        assert "uber_gdp" in uber_config, "uber config should have 'uber_gdp'"
        assert "icon_url" in uber_config["uber_gdp"], "uber_gdp should have 'icon_url'"
        
        uber_gdp_url = uber_config["uber_gdp"]["icon_url"]
        assert isinstance(uber_gdp_url, str), "icon_url should be a string"
        assert self._is_valid_url(uber_gdp_url), f"Invalid URL: {uber_gdp_url}"
        
        logger.info("✅ Fleet config validated")
        logger.info(f"   Uber Blue: {uber_blue_url}")
        logger.info(f"   Uber GDP: {uber_gdp_url}")
    
    def test_validate_outages(self, api_context: APIRequestContext, test_data: dict):
        """Validate outages field"""
        logger.info("========== 🚀 TEST: Validate Outages ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "outages" in data, "Response should have 'outages' field"
        assert isinstance(data["outages"], list), "outages should be an array"
        
        logger.info(f"✅ Outages field validated (count: {len(data['outages'])})")
    
    def test_validate_charging_tags(self, api_context: APIRequestContext, test_data: dict):
        """Validate charging tags list"""
        logger.info("========== 🚀 TEST: Validate Charging Tags ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "charging_tags_list" in data
        charging_tags_list = data["charging_tags_list"]
        
        assert "charging_tags" in charging_tags_list
        charging_tags = charging_tags_list["charging_tags"]
        assert isinstance(charging_tags, list), "charging_tags should be an array"
        
        # Validate each charging tag structure
        for tag in charging_tags:
            assert "title_en" in tag, "Tag should have 'title_en' field"
            assert "key" in tag, "Tag should have 'key' field"
            assert "is_selected" in tag, "Tag should have 'is_selected' field"
            assert "l10n_key" in tag, "Tag should have 'l10n_key' field"
            
            assert isinstance(tag["title_en"], str), "title_en should be a string"
            assert isinstance(tag["key"], str), "key should be a string"
            assert isinstance(tag["is_selected"], bool), "is_selected should be a boolean"
            assert isinstance(tag["l10n_key"], str), "l10n_key should be a string"
        
        logger.info(f"✅ Validated {len(charging_tags)} charging tags")
    
    def test_validate_pending_charge(self, api_context: APIRequestContext, test_data: dict):
        """Validate pending charge field"""
        logger.info("========== 🚀 TEST: Validate Pending Charge ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "pending_charge" in data, "Response should have 'pending_charge' field"
        
        # pending_charge can be string or null
        pending_charge = data["pending_charge"]
        assert pending_charge is None or isinstance(pending_charge, str), \
            "pending_charge should be either string or null"
        
        logger.info(f"✅ Pending charge validated: {pending_charge}")
    
    def test_validate_timed_banner(self, api_context: APIRequestContext, test_data: dict):
        """Validate timed banner message"""
        logger.info("========== 🚀 TEST: Validate Timed Banner ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        assert "timed_banner_message" in data, "Response should have 'timed_banner_message' field"
        
        logger.info("✅ Timed banner message field validated")
    
    def test_complete_home_structure(self, api_context: APIRequestContext, test_data: dict):
        """Comprehensive validation of entire home response structure"""
        logger.info("========== 🚀 TEST: Complete Home Structure Validation ==========")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Content-Type": "application/json",
            "Isguest": "true",
            "fleet_prefix": "presto_tnc",
            "fleet_region": "norcal"
        }
        
        response = api_context.get("/api/2.2/home", headers=headers)
        data = response.json()["data"]
        
        # Check all required top-level fields
        required_fields = [
            "user_account",
            "user_subscription",
            "user_vehicle",
            "regions",
            "connectors_info",
            "issue_list",
            "features",
            "fleet_config",
            "outages",
            "charging_tags_list",
            "pending_charge",
            "timed_banner_message"
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in data:
                missing_fields.append(field)
        
        assert len(missing_fields) == 0, f"Missing required fields: {missing_fields}"
        
        logger.info("✅ Complete home structure validated")
        logger.info(f"   All {len(required_fields)} required fields present")
    
    # Helper method
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        url_pattern = r'^https?://[^\s$.?#].[^\s]*$'
        return bool(re.match(url_pattern, url))


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])