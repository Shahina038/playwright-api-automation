"""
Pytest Configuration and Fixtures

This file contains all pytest fixtures, hooks, and configuration that is
shared across all test files. Fixtures defined here are automatically
available in all test files without needing to import them.
"""

import pytest
import json
import string
import random
import logging
import os
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, APIRequestContext, Playwright
from config import config
from dotenv import load_dotenv

load_dotenv()

@pytest.fixture(scope="session")
def base_url(request):
    """Get base URL from environment variable or command line override"""
    # First check for command line override
    url_override = request.config.getoption("--base-url") if hasattr(request.config, 'getoption') else None
    if url_override:
        logger.info(f"Using base URL from command line: {url_override}")
        return url_override
    
    # Then check environment variable
    url = os.getenv("BASE_URL", "").strip()
    if url:
        logger.info(f"Using base URL from .env: {url}")
        return url
    
    # Fallback to config-based URL
    from config import config as cfg
    if cfg.base_url:
        logger.info(f"Using base URL from config: {cfg.base_url}")
        return cfg.base_url
    
    raise ValueError("BASE_URL not found in environment variables or config. Check your .env file")


# Setup logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format=config.LOG_FORMAT
)
logger = logging.getLogger(__name__)


def generate_fcm(length: int = 20) -> str:
    """
    Generate random FCM (Firebase Cloud Messaging) token
    
    Args:
        length (int): Length of the token to generate
        
    Returns:
        str: Random alphanumeric string
    """
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


@pytest.fixture(scope="session")
def playwright_instance():
    """
    Create Playwright instance for the entire test session
    
    Scope: session - Created once for all tests, shared across all test files
    
    Yields:
        Playwright: Playwright instance
    """
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def api_context(playwright_instance: Playwright, base_url) -> APIRequestContext:
    """
    Create API request context for the entire test session
    
    This context is used to make API requests. It's configured with:
    - Base URL from config
    - Default headers (Content-Type, fleet_prefix, fleet_region)
    - Timeout settings
    
    Scope: session - Shared across all test files
    
    Args:
        playwright_instance: Playwright instance from fixture
        base_url: Base URL from fixture
        
    Yields:
        APIRequestContext: API request context for making HTTP requests
    """
    logger.info(f"Creating API context for environment: {os.getenv('ENVIRONMENT', config.ENVIRONMENT)}")
    logger.info(f"Base URL: {base_url}")
    
    # Create API request context with base configuration
    context = playwright_instance.request.new_context(
        base_url=base_url,
        extra_http_headers={
            "Content-Type": "application/json",
            "fleet_prefix": config.FLEET_PREFIX,
            "fleet_region": config.FLEET_REGION
        },
        timeout=config.TIMEOUT
    )
    
    yield context
    
    # Cleanup: Dispose context after all tests complete
    logger.info("Disposing API context")
    context.dispose()


@pytest.fixture(scope="session")
def test_data():
    """
    Shared test data across all test files
    
    This fixture provides a dictionary that persists across all tests.
    Tests can store and retrieve data like tokens, user info, etc.
    
    The data flows through tests:
    1. test_01 creates guest user → stores access_token
    2. test_02 sends OTP → uses access_token
    3. test_03 verifies OTP → stores user_access_token
    4. test_04 gets home data → uses user_access_token
    
    Scope: session - Same data shared across all test files
    
    Returns:
        dict: Dictionary containing all test data
    """
    data = {
        # Auto-generated data
        "fcm": generate_fcm(20),
        
        # Test configuration from .env
        "mobile_number": config.MOBILE_NUMBER,
        "country_code": config.COUNTRY_CODE,
        "otp": config.DEFAULT_OTP,
        
        # Device information
        "device_name": "samsung",
        "device_os": "Android",
        "device_os_version": "33",
        
        # Vehicle information
        "vehicle_make": "Audi",
        "vehicle_model": "Q4 e-tron",
        
        # Tokens (will be populated by tests)
        "access_token": None,           # Set by test_01
        "user_access_token": None,      # Set by test_03

        "station_id": None              # Set by test_05
    }
    
    logger.info("="*80)
    logger.info("Test Data Initialized")
    logger.info(f"FCM Token: {data['fcm']}")
    logger.info(f"Mobile Number: {data['country_code']}{data['mobile_number']}")
    logger.info(f"Device: {data['device_name']} ({data['device_os']} {data['device_os_version']})")
    logger.info("="*80)
    
    return data


@pytest.fixture(autouse=True)
def log_test_info(request):
    """
    Automatically log information before and after each test
    
    This fixture runs automatically for every test (autouse=True).
    It logs test name, file, and timing information.
    
    Args:
        request: Pytest request object containing test information
    """
    test_name = request.node.name
    test_file = request.node.fspath
    test_class = request.cls.__name__ if request.cls else "No Class"
    
    logger.info("")
    logger.info("="*80)
    logger.info(f"TEST: {test_name}")
    logger.info(f"CLASS: {test_class}")
    logger.info(f"FILE: {test_file}")
    logger.info(f"TIME: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("="*80)
    
    yield  # Test runs here
    
    logger.info("="*80)
    logger.info(f"COMPLETED: {test_name}")
    logger.info("="*80)
    logger.info("")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """
    Configure pytest before test collection
    
    This hook runs before pytest starts collecting tests.
    It sets up directories and registers custom markers.
    
    Args:
        config: Pytest config object
    """
    # Create reports directory if it doesn't exist
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    
    # Create allure results directory
    allure_dir = Path("reports/allure-results")
    allure_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Reports directory: {report_dir.absolute()}")
    
    # Register custom markers
    config.addinivalue_line("markers", "smoke: mark test as smoke test")
    config.addinivalue_line("markers", "regression: mark test as regression test")
    config.addinivalue_line("markers", "auth: mark test as authentication test")
    config.addinivalue_line("markers", "home: mark test as home page test")
    config.addinivalue_line("markers", "api: mark test as API test")


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    """
    Called after Session object creation, before test collection
    
    This logs session start information.
    
    Args:
        session: Pytest session object
    """
    env_base_url = os.getenv('BASE_URL', 'Not set')
    config_base_url = config.base_url
    
    logger.info("")
    logger.info("="*80)
    logger.info("PYTEST SESSION STARTED")
    logger.info("="*80)
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', config.ENVIRONMENT)}")
    logger.info(f"BASE_URL from .env: {env_base_url}")
    logger.info(f"BASE_URL from config: {config_base_url}")
    logger.info(f"Fleet Prefix: {config.FLEET_PREFIX}")
    logger.info(f"Fleet Region: {config.FLEET_REGION}")
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info("="*80)
    logger.info("")


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    """
    Called after whole test run finished, right before returning exit status
    
    This logs session finish information and exit status.
    
    Args:
        session: Pytest session object
        exitstatus: Exit status code
    """
    logger.info("")
    logger.info("="*80)
    logger.info("PYTEST SESSION FINISHED")
    logger.info("="*80)
    logger.info(f"Exit status: {exitstatus}")
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info("="*80)
    
    # Exit status meanings:
    # 0 - All tests passed
    # 1 - Tests were collected and run but some failed
    # 2 - Test execution was interrupted
    # 3 - Internal error
    # 4 - pytest command line usage error
    # 5 - No tests were collected
    
    status_messages = {
        0: "✅ All tests passed successfully!",
        1: "❌ Some tests failed",
        2: "⚠️ Test execution interrupted",
        3: "❌ Internal error occurred",
        4: "❌ Command line usage error",
        5: "⚠️ No tests were collected"
    }
    
    logger.info(status_messages.get(exitstatus, f"Unknown exit status: {exitstatus}"))
    logger.info("="*80)
    logger.info("")


def pytest_addoption(parser):
    """
    Add custom command line options to pytest
    
    These options can be used when running tests:
    - pytest --env=staging
    - pytest --mobile=1234567890
    - pytest --base-url=https://api.example.com
    
    Args:
        parser: Pytest parser object
    """
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        help="Environment to run tests against: dev, staging, production"
    )
    parser.addoption(
        "--mobile",
        action="store",
        default=None,
        help="Mobile number for testing"
    )
    parser.addoption(
        "--base-url",
        action="store",
        default=None,
        help="Override base URL for API requests"
    )


@pytest.fixture(scope="session")
def environment(request):
    """
    Get environment from command line
    
    Usage: pytest --env=staging
    
    Args:
        request: Pytest request object
        
    Returns:
        str: Environment name
    """
    return request.config.getoption("--env")


@pytest.fixture(scope="session")
def mobile_number(request):
    """
    Get mobile number from command line or config
    
    Usage: pytest --mobile=1234567890
    
    Args:
        request: Pytest request object
        
    Returns:
        str: Mobile number
    """
    return request.config.getoption("--mobile") or config.MOBILE_NUMBER


@pytest.fixture(scope="session")
def base_url_override(request):
    """
    Get base URL override from command line
    
    Usage: pytest --base-url=https://api.example.com
    
    Args:
        request: Pytest request object
        
    Returns:
        str: Base URL override or None
    """
    return request.config.getoption("--base-url")


def pytest_collection_modifyitems(config, items):
    """
    Modify test collection to ensure correct execution order
    
    Tests are sorted by filename to ensure:
    1. test_01_create_guest_user.py runs first
    2. test_02_send_otp.py runs second
    3. test_03_verify_otp.py runs third
    4. test_04_home.py runs last
    
    Args:
        config: Pytest config object
        items: List of collected test items
    """
    # Sort items by file path to ensure correct order
    items.sort(key=lambda item: str(item.fspath))
    
    logger.info("")
    logger.info("="*80)
    logger.info("TEST EXECUTION ORDER:")
    logger.info("="*80)
    for i, item in enumerate(items, 1):
        logger.info(f"{i}. {item.nodeid}")
    logger.info("="*80)
    logger.info("")


# HTML Report customization (if pytest-html is installed)
def pytest_html_report_title(report):
    """
    Customize HTML report title
    
    Args:
        report: HTML report object
    """
    report.title = "Playwright API Test Report - Presto Charging"


def pytest_html_results_summary(prefix, summary, postfix):
    """
    Add custom summary information to HTML report
    
    Args:
        prefix: List to add content before summary
        summary: Summary section
        postfix: List to add content after summary
    """
    prefix.extend([
        f"<p><strong>Environment:</strong> {os.getenv('ENVIRONMENT', config.ENVIRONMENT)}</p>",
        f"<p><strong>Base URL:</strong> {os.getenv('BASE_URL', 'Not configured')}</p>",
        f"<p><strong>Fleet:</strong> {config.FLEET_PREFIX} ({config.FLEET_REGION})</p>",
        f"<p><strong>Test Execution Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>"
    ])


# Optional: Test retry logic for flaky tests
def pytest_runtest_makereport(item, call):
    """
    Make test report - can be used to add retry logic
    
    Args:
        item: Test item
        call: Test call info
    """
    if call.excinfo is not None and call.excinfo.typename != "Skipped":
        # Test failed - could add custom retry logic here if needed
        logger.warning(f"Test failed: {item.nodeid}")
        logger.warning(f"Error: {call.excinfo.typename}: {call.excinfo.value}")


# Test result tracking
pytest_test_results = {}

def pytest_runtest_logreport(report):
    """
    Track test results for summary
    
    Args:
        report: Test report object
    """
    if report.when == "call":
        pytest_test_results[report.nodeid] = report.outcome.upper()


# Print summary at end
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """
    Add custom terminal summary at the end of test run
    
    Args:
        terminalreporter: Terminal reporter object
        exitstatus: Exit status
        config: Pytest config object
    """
    terminalreporter.write_sep("=", "TEST EXECUTION SUMMARY")
    
    # Get environment from env variable, not command line option
    env = os.getenv("ENVIRONMENT", "Not specified")
    terminalreporter.write_line(f"Environment: {env}")
    
    # Get base URL from env variable, not command line option
    base_url_value = os.getenv("BASE_URL", "Not specified")
    terminalreporter.write_line(f"Base URL: {base_url_value}")
    
    terminalreporter.write_line(f"Total Tests: {len(pytest_test_results)}")
    terminalreporter.write_line(f"Passed: {list(pytest_test_results.values()).count('PASSED')}")
    terminalreporter.write_line(f"Failed: {list(pytest_test_results.values()).count('FAILED')}")
    terminalreporter.write_sep("=", "")