"""
Guest User Flow - Step 5: Station Details
"""
import pytest
import logging
from playwright.sync_api import APIRequestContext

logger = logging.getLogger(__name__)


@pytest.mark.guest_user
class TestStationDetails:
    
    def test_get_station_details(self, api_context: APIRequestContext, test_data: dict):
        """Get detailed information for a specific station"""
        logger.info("========== 🚀 GUEST USER: Get Station Details ==========")
        
        # Use station_id from previous test
        station_id = test_data.get("station_id")
        assert station_id, "station_id not found. Run test_04_list_stations first"
        
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        # Coordinates for the request
        latitude = 40.7128
        longitude = -74.0060
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}?latitude={latitude}&longitude={longitude}",
            headers=headers
        )
        
        # Assertions
        assert response.status == 200, f"Expected 200, got {response.status}"
        
        response_data = response.json()
        assert response_data["status"] is True
        assert response_data["status_message"] == "station detail"
        
        station = response_data["data"]
        
        # Validate main fields
        assert station["station_id"] == station_id
        assert "station_name" in station
        assert "cpo_name" in station
        assert "address" in station
        assert "latitude" in station
        assert "longitude" in station
        
        logger.info(f"✅ Station details retrieved")
        logger.info(f"   Station: {station['station_name']}")
        logger.info(f"   CPO: {station['cpo_name']}")
        logger.info(f"   Address: {station['address']}")
    
    def test_validate_address_components(self, api_context: APIRequestContext, test_data: dict):
        """Validate address components structure"""
        logger.info("========== 🚀 Validate Address Components ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}?latitude=40.7128&longitude=-74.0060",
            headers=headers
        )
        
        station = response.json()["data"]
        address_components = station["address_components"]
        
        # Validate address structure
        assert "street_address" in address_components
        assert "city" in address_components
        assert "state" in address_components
        assert "postal_code" in address_components
        assert "country_code" in address_components
        
        # Validate data types
        assert isinstance(address_components["street_address"], str)
        assert isinstance(address_components["city"], str)
        assert isinstance(address_components["state"], str)
        assert len(address_components["state"]) == 2, "State should be 2 characters"
        assert address_components["country_code"] == "USA"
        
        logger.info("✅ Address components validated")
    
    def test_validate_pricing_info(self, api_context: APIRequestContext, test_data: dict):
        """Validate pricing information"""
        logger.info("========== 🚀 Validate Pricing Info ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}?latitude=40.7128&longitude=-74.0060",
            headers=headers
        )
        
        station = response.json()["data"]
        
        # Validate price_per_kwh_now
        assert "price_per_kwh_now" in station
        price_now = station["price_per_kwh_now"]
        assert "on_peak" in price_now
        assert "price" in price_now
        assert isinstance(price_now["on_peak"], bool)
        assert isinstance(price_now["price"], (int, float))
        assert price_now["price"] >= 0, "Price should be non-negative"
        
        # Validate prices object
        assert "prices" in station
        prices = station["prices"]
        
        required_price_fields = [
            "morning_time", "morning_price", "on_peak_price",
            "off_peak_price", "session_price", "pay_as_you_go",
            "has_valid_pass", "time_bands"
        ]
        
        for field in required_price_fields:
            assert field in prices, f"Missing price field: {field}"
        
        # Validate time_bands
        assert isinstance(prices["time_bands"], list)
        if len(prices["time_bands"]) > 0:
            time_band = prices["time_bands"][0]
            assert "start_time" in time_band
            assert "end_time" in time_band
            assert "price" in time_band
            assert "is_peak_time" in time_band
        
        logger.info("✅ Pricing info validated")
        logger.info(f"   Current price: ${price_now['price']}/kWh")
        logger.info(f"   Peak time: {price_now['on_peak']}")
    
    def test_validate_operating_hours(self, api_context: APIRequestContext, test_data: dict):
        """Validate station operating hours"""
        logger.info("========== 🚀 Validate Operating Hours ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}?latitude=40.7128&longitude=-74.0060",
            headers=headers
        )
        
        station = response.json()["data"]
        
        # Validate operating hours fields
        assert "opens_at" in station
        assert "closes_at" in station
        assert "is_twenty_four_hours" in station
        
        # Validate ISO timestamp format
        import re
        iso_pattern = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$'
        assert re.match(iso_pattern, station["opens_at"]), "Invalid opens_at format"
        assert re.match(iso_pattern, station["closes_at"]), "Invalid closes_at format"
        
        logger.info("✅ Operating hours validated")
        logger.info(f"   Opens: {station['opens_at']}")
        logger.info(f"   Closes: {station['closes_at']}")
        logger.info(f"   24/7: {station['is_twenty_four_hours']}")
    
    def test_validate_parking_fee(self, api_context: APIRequestContext, test_data: dict):
        """Validate parking/idling fee information"""
        logger.info("========== 🚀 Validate Parking Fee ==========")
        
        station_id = test_data.get("station_id")
        headers = {
            "Token": test_data["access_token"],
            "Isguest": "true",
            # "fleet_prefix": "presto_tnc",
            # "fleet_region": "norcal"
        }
        
        response = api_context.get(
            f"/api/2.0/stations/{station_id}?latitude=40.7128&longitude=-74.0060",
            headers=headers
        )
        
        station = response.json()["data"]
        prices = station["prices"]
        
        # Check if parking_fee exists
        if "parking_fee" in prices and prices["parking_fee"] is not None:
            parking_fee = prices["parking_fee"]
            
            # Validate parking fee structure
            assert "text" in parking_fee
            assert "egregious" in parking_fee
            assert "currency" in parking_fee
            assert "idling_fees_data" in parking_fee
            
            assert isinstance(parking_fee["text"], str)
            assert isinstance(parking_fee["egregious"], bool)
            assert isinstance(parking_fee["idling_fees_data"], list)
            
            # Validate idling fees data
            if len(parking_fee["idling_fees_data"]) > 0:
                idling_fee = parking_fee["idling_fees_data"][0]
                assert "idling_fee_per_minute" in idling_fee
                assert "min_duration_minutes" in idling_fee
                assert "egregious" in idling_fee
                
                assert isinstance(idling_fee["idling_fee_per_minute"], (int, float))
                assert isinstance(idling_fee["min_duration_minutes"], (int, float))
                assert isinstance(idling_fee["egregious"], bool)
            
            logger.info("✅ Parking fee validated")
            logger.info(f"   Fee info: {parking_fee['text']}")
            logger.info(f"   Egregious: {parking_fee['egregious']}")
        else:
            logger.info("✅ No parking fee for this station")
    
    def test_get_station_chargers(self, api_context: APIRequestContext, test_data: dict):
        """Get list of chargers at the station"""
        logger.info("========== 🚀 Get Station Chargers ==========")
        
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
        
        assert response.status == 200
        response_data = response.json()
        assert "Supported chargers" in response_data["status_message"]
        
        chargers = response_data["data"]
        assert isinstance(chargers, list), "Chargers should be an array"
        
        if len(chargers) > 0:
            first_charger = chargers[0]
            
            # Validate charger structure
            required_fields = [
                "evse_uuid", "evse_name", "evse_display_name",
                "status", "evse_id", "connectors", "placement", "bad_evse"
            ]
            
            for field in required_fields:
                assert field in first_charger, f"Missing charger field: {field}"
            
            # Validate connector structure
            assert len(first_charger["connectors"]) > 0, "Should have at least one connector"
            connector = first_charger["connectors"][0]
            
            connector_fields = [
                "name", "power", "status", "image",
                "id", "connector_id", "placement", "power_type"
            ]
            
            for field in connector_fields:
                assert field in connector, f"Missing connector field: {field}"
            
            # Store evse_uuid for potential future tests
            test_data["evse_uuid"] = first_charger["evse_uuid"]
            
            logger.info(f"✅ Found {len(chargers)} chargers")
            logger.info(f"   First charger: {first_charger['evse_display_name']}")
            logger.info(f"   Status: {first_charger['status']}")
            logger.info(f"   Connectors: {len(first_charger['connectors'])}")
        else:
            logger.info("✅ No chargers found at this station")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])