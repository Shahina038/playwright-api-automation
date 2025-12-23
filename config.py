"""
Configuration Management for Playwright API Tests

This module manages all configuration settings for different environments.
It loads settings from .env file and provides easy access to all config values.
"""

import os
from typing import Dict, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file (in current directory)
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(env_path, override=True)
else:
    # Fallback to standard load_dotenv (searches current directory)
    load_dotenv(override=True)


class Config:
    """Configuration class for test environments"""
    
    # Current environment (dev, staging, production)
    ENVIRONMENT = os.getenv("ENVIRONMENT", "dev")
    
    # Base URLs for different environments
    BASE_URLS: Dict[str, str] = {
        "dev": "https://api-dev.chargepass.com",
        "staging": "https://staging-api.prestocharging.com",
        "production": "https://api.prestocharging.com"
    }
    
    @property
    def base_url(self) -> str:
        """
        Get base URL for current environment
        
        Returns:
            str: Base URL for the current environment
        """
        # Get from environment variable first, strip whitespace
        env_url = os.getenv("BASE_URL", "").strip()
        if env_url:
            return env_url
        
        # Fallback to environment-based URL
        return self.BASE_URLS.get(self.ENVIRONMENT, self.BASE_URLS["dev"])
    
    # Fleet configuration
    FLEET_PREFIX = os.getenv("FLEET_PREFIX", "presto_tnc")
    FLEET_REGION = os.getenv("FLEET_REGION", "norcal")
    
    # Test data configuration
    MOBILE_NUMBER = os.getenv("MOBILE_NUMBER", "8078297740")
    COUNTRY_CODE = os.getenv("COUNTRY_CODE", "+1")
    DEFAULT_OTP = os.getenv("DEFAULT_OTP", "1111")
    
    # Authentication tokens (can be set from environment or command line)
    # These are useful if you want to skip authentication and use existing tokens
    GUEST_ACCESS_TOKEN = os.getenv("GUEST_ACCESS_TOKEN", None)
    USER_ACCESS_TOKEN = os.getenv("USER_ACCESS_TOKEN", None)
    
    # Test execution configuration
    TIMEOUT = int(os.getenv("TIMEOUT", "30000"))  # 30 seconds
    RETRY_COUNT = int(os.getenv("RETRY_COUNT", "2"))
    PARALLEL_WORKERS = int(os.getenv("PARALLEL_WORKERS", "4"))
    
    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Report paths
    REPORT_DIR = "reports"
    HTML_REPORT = f"{REPORT_DIR}/report.html"
    JSON_REPORT = f"{REPORT_DIR}/report.json"
    JUNIT_REPORT = f"{REPORT_DIR}/junit.xml"
    ALLURE_RESULTS = f"{REPORT_DIR}/allure-results"
    
    @classmethod
    def get_headers(
        cls, 
        token: Optional[str] = None, 
        is_guest: bool = False,
        fleet_prefix: Optional[str] = None,
        fleet_region: Optional[str] = None,
        extra_headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, str]:
        """
        Generate request headers for API calls
        
        Args:
            token (str, optional): Authentication token (guest or user token)
            is_guest (bool, optional): Whether this is a guest request
            fleet_prefix (str, optional): Override default fleet prefix
            fleet_region (str, optional): Override default fleet region
            extra_headers (dict, optional): Additional custom headers
            
        Returns:
            Dict[str, str]: Dictionary of headers
            
        Example:
            # For guest user
            headers = config.get_headers(
                token=guest_token, 
                is_guest=True
            )
            
            # For logged in user
            headers = config.get_headers(
                token=user_token, 
                is_guest=False
            )
            
            # For Revel with custom headers
            headers = config.get_headers(
                token=user_token,
                fleet_prefix="revel_rac",
                extra_headers={"x-app-partner": "revel"}
            )
        """
        headers = {
            "Content-Type": "application/json",
            "fleet_prefix": fleet_prefix or cls.FLEET_PREFIX,
            "fleet_region": fleet_region or cls.FLEET_REGION
        }
        
        # Add authentication token
        if token:
            headers["Token"] = token
        
        # Add guest flag if needed
        if is_guest:
            headers["Isguest"] = "true"
        
        # Add any extra headers
        if extra_headers:
            headers.update(extra_headers)
        
        return headers
    
    @classmethod
    def get_guest_headers(cls, token: str, **kwargs) -> Dict[str, str]:
        """
        Convenience method to get headers for guest user
        
        Args:
            token (str): Guest access token
            **kwargs: Additional parameters to pass to get_headers
            
        Returns:
            Dict[str, str]: Headers with guest configuration
        """
        return cls.get_headers(token=token, is_guest=True, **kwargs)
    
    @classmethod
    def get_user_headers(cls, token: str, **kwargs) -> Dict[str, str]:
        """
        Convenience method to get headers for logged in user
        
        Args:
            token (str): User access token
            **kwargs: Additional parameters to pass to get_headers
            
        Returns:
            Dict[str, str]: Headers with user configuration
        """
        return cls.get_headers(token=token, is_guest=False, **kwargs)
    
    @classmethod
    def validate_config(cls) -> bool:
        """
        Validate that all required configuration is present
        
        Returns:
            bool: True if configuration is valid
            
        Raises:
            ValueError: If required configuration is missing or invalid
        """
        # Create instance to access property
        instance = cls()
        
        # Check environment is set
        if not cls.ENVIRONMENT:
            raise ValueError("ENVIRONMENT is not set")
        
        # Check base URL is available
        if not instance.base_url:
            raise ValueError(f"Invalid environment: {cls.ENVIRONMENT}. No BASE_URL found.")
        
        # Check fleet configuration
        if not cls.FLEET_PREFIX:
            raise ValueError("FLEET_PREFIX is not set")
        
        if not cls.FLEET_REGION:
            raise ValueError("FLEET_REGION is not set")
        
        # Check test data
        if not cls.MOBILE_NUMBER:
            raise ValueError("MOBILE_NUMBER is not set")
        
        print(f"✅ Configuration validated successfully")
        print(f"   Environment: {cls.ENVIRONMENT}")
        print(f"   Base URL: {instance.base_url}")
        print(f"   Fleet: {cls.FLEET_PREFIX} ({cls.FLEET_REGION})")
        
        return True
    
    @classmethod
    def print_config(cls):
        """Print current configuration (for debugging)"""
        instance = cls()
        print("\n" + "="*60)
        print("CONFIGURATION SETTINGS")
        print("="*60)
        print(f"Environment:      {cls.ENVIRONMENT}")
        print(f"Base URL:         {instance.base_url}")
        print(f"Fleet Prefix:     {cls.FLEET_PREFIX}")
        print(f"Fleet Region:     {cls.FLEET_REGION}")
        print(f"Mobile Number:    {cls.MOBILE_NUMBER}")
        print(f"Country Code:     {cls.COUNTRY_CODE}")
        print(f"Default OTP:      {cls.DEFAULT_OTP}")
        print(f"Timeout:          {cls.TIMEOUT}ms")
        print(f"Retry Count:      {cls.RETRY_COUNT}")
        print(f"Log Level:        {cls.LOG_LEVEL}")
        
        # Show if tokens are configured
        if cls.GUEST_ACCESS_TOKEN:
            print(f"Guest Token:      ***{cls.GUEST_ACCESS_TOKEN[-10:]}")
        if cls.USER_ACCESS_TOKEN:
            print(f"User Token:       ***{cls.USER_ACCESS_TOKEN[-10:]}")
        
        print("="*60 + "\n")


# Create singleton instance
config = Config()

# Validate configuration when module is imported
try:
    config.validate_config()
except ValueError as e:
    print(f"❌ Configuration Error: {e}")
    print(f"   Please check your .env file")
    raise


# If running this file directly, print configuration
if __name__ == "__main__":
    config.print_config()