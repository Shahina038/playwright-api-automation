"""
Test: Get Chargers for Station
Endpoint: GET /api/2.0/stations/{station_id}/chargers
"""
import pytest
import re
import logging
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.smoke
@pytest.mark.guest_user
@pytest.mark.stations
class TestStationChargers:
    
    def test_get_station_chargers_success(self, api_context: APIRequestContext, test_data: dict):
        """Test getting chargers for a specific station"""
        logger.info("========== 🚀 TEST: Get Station Chargers ==========")
        
        # Get station_id from previous test or use default
        station_id = test_data.get("station_id")
        assert station_id, "station_id not found. Run test_04_list_stations first"
        
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        # Validate status code
        assert response.status == 200, f"Expected 200, got {response.status}"
        
        response_data = response.json()
        
        # Validate response message
        assert "Supported chargers" in response_data["status_message"], \
            f"Expected 'Supported chargers' in message, got: {response_data['status_message']}"
        
        logger.info("✅ Station chargers retrieved successfully")
        logger.info(f"   Station ID: {station_id}")
        logger.info(f"   Chargers found: {len(response_data['data'])}")
        
        # Store first evse_uuid for future tests
        if len(response_data["data"]) > 0:
            test_data["evse_uuid"] = response_data["data"][0]["evse_uuid"]
            logger.info(f"   Stored EVSE UUID: {test_data['evse_uuid']}")
    
    def test_validate_data_structure(self, api_context: APIRequestContext, test_data: dict):
        """Validate the data array structure"""
        logger.info("========== 🚀 TEST: Validate Data Structure ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        response_data = response.json()
        
        # Verify data is an array
        assert "data" in response_data, "Response should have 'data' field"
        assert isinstance(response_data["data"], list), "data should be an array"
        
        logger.info(f"✅ Data structure validated (array with {len(response_data['data'])} items)")
    
    def test_validate_evse_uuid_not_null(self, api_context: APIRequestContext, test_data: dict):
        """Verify evse_uuid is not null for all chargers"""
        logger.info("========== 🚀 TEST: Validate EVSE UUID Not Null ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        evse_data = response.json()["data"]
        
        # Check all evse_uuid values are not null
        for evse in evse_data:
            assert evse["evse_uuid"] is not None, \
                f"evse_uuid should not be null for {evse.get('evse_name')}"
            assert evse["evse_uuid"], \
                f"evse_uuid should not be empty for {evse.get('evse_name')}"
        
        logger.info(f"✅ All {len(evse_data)} chargers have valid evse_uuid")
    
    def test_validate_bad_evse_boolean(self, api_context: APIRequestContext, test_data: dict):
        """Verify bad_evse is a boolean for all chargers"""
        logger.info("========== 🚀 TEST: Validate bad_evse is Boolean ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        evse_data = response.json()["data"]
        
        # Check all bad_evse values are boolean
        for evse in evse_data:
            assert isinstance(evse["bad_evse"], bool), \
                f"bad_evse should be boolean for {evse.get('evse_name')}, got {type(evse['bad_evse'])}"
        
        logger.info(f"✅ All {len(evse_data)} chargers have boolean bad_evse field")
    
    def test_validate_evse_fields(self, api_context: APIRequestContext, test_data: dict):
        """Validate all required EVSE fields and their types"""
        logger.info("========== 🚀 TEST: Validate EVSE Fields ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        evse_data = response.json()["data"]
        
        # Required fields for each EVSE
        required_fields = [
            "evse_uuid",
            "evse_name",
            "evse_display_name",
            "status",
            "evse_id",
            "connectors",
            "placement",
            "bad_evse",
            "last_updated"
        ]
        
        # UUID regex pattern
        uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        
        for i, evse in enumerate(evse_data):
            # Check all required fields exist
            for field in required_fields:
                assert field in evse, \
                    f"EVSE #{i+1} missing required field: {field}"
            
            # Validate evse_uuid format (UUID)
            assert re.match(uuid_pattern, evse["evse_uuid"], re.IGNORECASE), \
                f"evse_uuid '{evse['evse_uuid']}' is not a valid UUID"
            
            # Validate field types
            assert isinstance(evse["evse_name"], str), \
                f"evse_name should be string, got {type(evse['evse_name'])}"
            
            assert isinstance(evse["evse_display_name"], str), \
                f"evse_display_name should be string, got {type(evse['evse_display_name'])}"
            
            assert isinstance(evse["status"], str), \
                f"status should be string, got {type(evse['status'])}"
            
            assert isinstance(evse["evse_id"], str), \
                f"evse_id should be string, got {type(evse['evse_id'])}"
            
            assert isinstance(evse["connectors"], list), \
                f"connectors should be array, got {type(evse['connectors'])}"
            
            assert len(evse["connectors"]) > 0, \
                f"connectors array should not be empty for {evse['evse_name']}"
            
            assert isinstance(evse["placement"], str), \
                f"placement should be string, got {type(evse['placement'])}"
            
            assert isinstance(evse["bad_evse"], bool), \
                f"bad_evse should be boolean, got {type(evse['bad_evse'])}"
            
            assert isinstance(evse["last_updated"], str), \
                f"last_updated should be string, got {type(evse['last_updated'])}"
        
        logger.info(f"✅ All EVSE fields validated for {len(evse_data)} chargers")
    
    def test_validate_connector_fields(self, api_context: APIRequestContext, test_data: dict):
        """Validate all required connector fields and their types"""
        logger.info("========== 🚀 TEST: Validate Connector Fields ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        evse_data = response.json()["data"]
        
        # Required connector fields
        required_connector_fields = [
            "name",
            "power",
            "status",
            "image",
            "id",
            "connector_id",
            "placement",
            "power_type"
        ]
        
        total_connectors = 0
        
        for evse in evse_data:
            connectors = evse["connectors"]
            
            for connector in connectors:
                total_connectors += 1
                
                # Check all required fields exist
                for field in required_connector_fields:
                    assert field in connector, \
                        f"Connector missing required field: {field} (EVSE: {evse['evse_name']})"
                
                # Validate field types
                assert isinstance(connector["name"], str), \
                    f"connector.name should be string"
                
                assert isinstance(connector["power"], str), \
                    f"connector.power should be string"
                
                assert isinstance(connector["status"], str), \
                    f"connector.status should be string"
                
                assert isinstance(connector["image"], str), \
                    f"connector.image should be string"
                
                assert isinstance(connector["id"], str), \
                    f"connector.id should be string"
                
                assert isinstance(connector["connector_id"], str), \
                    f"connector.connector_id should be string"
                
                assert isinstance(connector["placement"], str), \
                    f"connector.placement should be string"
                
                assert isinstance(connector["power_type"], str), \
                    f"connector.power_type should be string"
        
        logger.info(f"✅ All connector fields validated")
        logger.info(f"   Total connectors validated: {total_connectors}")
    
    def test_comprehensive_validation(self, api_context: APIRequestContext, test_data: dict):
        """Comprehensive validation combining all checks"""
        logger.info("========== 🚀 TEST: Comprehensive Validation ==========")
        
        station_id = test_data.get("station_id", "dce54e44-3cf6-4e04-9eb3-bfc4335612ae")
        
        headers = {
            "Token": test_data.get("access_token", ""),
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}/chargers",
            headers=headers
        )
        
        # Status validation
        assert response.status == 200
        
        response_data = response.json()
        
        # Message validation
        assert "Supported chargers" in response_data["status_message"]
        
        # Data structure validation
        assert isinstance(response_data["data"], list)
        
        evse_data = response_data["data"]
        
        if len(evse_data) == 0:
            logger.warning("⚠️  No chargers found at this station")
            return
        
        # Summary statistics
        total_evses = len(evse_data)
        total_connectors = sum(len(evse["connectors"]) for evse in evse_data)
        available_evses = sum(1 for evse in evse_data if evse["status"].lower() == "available")
        bad_evses = sum(1 for evse in evse_data if evse["bad_evse"] is True)
        
        # Log summary
        logger.info("="*60)
        logger.info("CHARGER SUMMARY")
        logger.info("="*60)
        logger.info(f"Station ID: {station_id}")
        logger.info(f"Total EVSEs: {total_evses}")
        logger.info(f"Total Connectors: {total_connectors}")
        logger.info(f"Available EVSEs: {available_evses}")
        logger.info(f"Bad EVSEs: {bad_evses}")
        logger.info("="*60)
        
        # Detailed EVSE information
        logger.info("\nEVSE DETAILS:")
        for i, evse in enumerate(evse_data, 1):
            logger.info(f"\n{i}. {evse['evse_display_name']}")
            logger.info(f"   UUID: {evse['evse_uuid']}")
            logger.info(f"   Status: {evse['status']}")
            logger.info(f"   Bad EVSE: {evse['bad_evse']}")
            logger.info(f"   Connectors: {len(evse['connectors'])}")
            
            for j, connector in enumerate(evse['connectors'], 1):
                logger.info(f"      {j}) {connector['name']} - {connector['power']} - {connector['status']}")
        
        logger.info("\n✅ Comprehensive validation completed")
    
    # def test_negative_invalid_station_id(self, api_context: APIRequestContext, test_data: dict):
    #     """Test with invalid station ID"""
    #     logger.info("========== 🚀 TEST: Invalid Station ID (Negative) ==========")
        
    #     invalid_station_id = "00000000-0000-0000-0000-000000000000"
        
    #     headers = {
    #         "Token": test_data.get("guest_access_token", ""),
    #         "Isguest": "true",
    #         "fleet_prefix": "presto_tnc",
    #         "fleet_region": "norcal"
    #     }
        
    #     response = api_context.get(
    #         f"/api/2.0/stations/{invalid_station_id}/chargers",
    #         headers=headers
    #     )
        
    #     # Should return error or empty data
    #     assert response.status in [200, 404], \
    #         f"Expected 200 or 404 for invalid station, got {response.status}"
        
    #     if response.status == 200:
    #         response_data = response.json()
    #         # If 200, data should be empty
    #         assert len(response_data["data"]) == 0, \
    #             "Should return empty data for invalid station"
        
    #     logger.info("✅ Invalid station ID handled correctly")
    
    # def test_negative_missing_token(self, api_context: APIRequestContext, test_data: dict):
    #     """Test without authentication token"""
    #     logger.info("========== 🚀 TEST: Missing Token (Negative) ==========")
        
    #     station_id = test_data.get("station_id", "dce54e44-3cf6-4e04-9eb3-bfc4335612ae")
        
    #     headers = {
    #         "Isguest": "true",
    #         "fleet_prefix": "presto_tnc",
    #         "fleet_region": "norcal"
    #         # No Token header
    #     }
        
    #     response = api_context.get(
    #         f"/api/2.0/stations/{station_id}/chargers",
    #         headers=headers
    #     )
        
    #     # Should return authentication error
    #     assert response.status in [401, 403], \
    #         f"Expected 401 or 403 for missing token, got {response.status}"
        
    #     logger.info("✅ Missing token handled correctly")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])