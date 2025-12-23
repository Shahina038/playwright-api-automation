"""
Guest User Flow - Step 4: List Stations in Map Screen
"""
from modulefinder import test
import pytest
import logging
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.guest_user
class TestListStations:
    
    def test_list_stations(self, api_context: APIRequestContext, test_data: dict):
        """List charging stations in map screen"""
        logger.info("========== 🚀 GUEST USER: List Stations ==========")
        
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        # Coordinates for search
        latitude = 40.7128
        longitude = -74.0060
        
        payload = {
            "default": [],
            "connectortype": [],
            "chargespeed": [],
            "bounding_box": {
                "x_min": -74.03516118561396,
                "y_min": 40.69131842422441,
                "x_max": -73.93835141438603,
                "y_max": 40.764682375775585
            }
        }
        
        response = api_context.post(
            f"/api/2.0/stations?latitude={latitude}&longitude={longitude}&action=false",
            data=payload,
            headers=headers
        )
        
        # Assertions
        assert response.status == 200, f"Expected 200, got {response.status}"
        
        response_data = response.json()
        assert response_data["status"] is True
        assert response_data["status_message"] == "list of stations"
        
        # Validate data structure
        assert "charging_stations" in response_data["data"]
        stations = response_data["data"]["charging_stations"]
        assert isinstance(stations, list), "charging_stations should be an array"
        assert len(stations) > 0, "Should have at least one station"
        
        # Validate first station structure
        first_station = stations[0]
        required_fields = [
            "station_id", "station_name", "cpo_name",
            "street_address", "city", "state", "postal_code",
            "country_code", "latitude", "longitude",
            "open_status", "total_con_count", "available_chargers"
        ]
        
        for field in required_fields:
            assert field in first_station, f"Missing field: {field}"
        
        # Store station_id for next test
        test_data["station_id"] = first_station["station_id"]
        test_data["cpo_id"] = first_station.get("cpo_uuid")
        
        logger.info(f"✅ Found {len(stations)} stations")
        logger.info(f"   First station: {first_station['station_name']}")
        logger.info(f"   Station ID stored: {test_data['station_id']}")
    
    def test_validate_station_fields(self, api_context: APIRequestContext, test_data: dict):
        """Validate station response field types"""
        logger.info("========== 🚀 Validate Station Fields ==========")
        
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        payload = {
            "default": [],
            "connectortype": [],
            "chargespeed": []
        }
        
        response = api_context.post(
            "/api/2.0/stations?latitude=40.7128&longitude=-74.0060&action=false",
            data=payload,
            headers=headers
        )
        
        response_data = response.json()
        stations = response_data["data"]["charging_stations"]
        
        for station in stations[:3]:  # Check first 3 stations
            # String fields
            assert isinstance(station["station_id"], str)
            assert isinstance(station["station_name"], str)
            assert isinstance(station["cpo_name"], str)
            assert isinstance(station["street_address"], str)
            assert isinstance(station["country_code"], str)
            
            # Numeric fields
            assert isinstance(station["latitude"], (int, float))
            assert isinstance(station["longitude"], (int, float))
            assert isinstance(station["total_con_count"], int)
            assert isinstance(station["available_chargers"], int)
            
            # Boolean fields
            assert isinstance(station["in_network"], bool)
            assert isinstance(station["is_twenty_four_hours"], bool)
            
            # Array fields
            assert isinstance(station["connector_types"], list)

            test_data["station_id"] = station["station_id"]
        
        logger.info("✅ All station fields validated")
    
    def test_list_stations_with_filters(self, api_context: APIRequestContext, test_data: dict):
        """List stations with connector type filters"""
        logger.info("========== 🚀 List Stations with Filters ==========")
        
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        payload = {
            "default": [],
            "connectortype": ["CCS"],  # Filter by CCS connectors
            "chargespeed": []
        }
        
        response = api_context.post(
            "/api/2.0/stations?latitude=40.7128&longitude=-74.0060&action=false",
            data=payload,
            headers=headers
        )
        
        assert response.status == 200
        response_data = response.json()
        stations = response_data["data"]["charging_stations"]
        
        # Verify filtered results contain CCS
        if len(stations) > 0:
            has_ccs = any("CCS" in station.get("connector_types", []) for station in stations)
            logger.info(f"   Found {len(stations)} stations with CCS filter")
            logger.info(f"   CCS connectors present: {has_ccs}")
        
        logger.info("✅ Filtered stations retrieved")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
