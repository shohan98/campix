"""
Test script to verify Swagger documentation is working correctly
"""

import requests
import json
import yaml

def test_swagger_endpoints():
    """Test that Swagger endpoints are accessible"""
    base_url = "http://localhost:8000"
    
    print("Testing Swagger Documentation Endpoints...")
    print("=" * 50)
    
    # Test Swagger UI
    try:
        response = requests.get(f"{base_url}/swagger/")
        if response.status_code == 200:
            print("✅ Swagger UI: Accessible")
        else:
            print(f"❌ Swagger UI: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Swagger UI: Error - {e}")
    
    # Test ReDoc
    try:
        response = requests.get(f"{base_url}/redoc/")
        if response.status_code == 200:
            print("✅ ReDoc: Accessible")
        else:
            print(f"❌ ReDoc: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ReDoc: Error - {e}")
    
    # Test API Schema (YAML format)
    try:
        response = requests.get(f"{base_url}/swagger.json")
        if response.status_code == 200:
            # Try to parse as YAML
            try:
                schema = yaml.safe_load(response.text)
                print("✅ API Schema (YAML): Accessible")
                print(f"   - Title: {schema.get('info', {}).get('title', 'N/A')}")
                print(f"   - Version: {schema.get('info', {}).get('version', 'N/A')}")
                print(f"   - Description: {schema.get('info', {}).get('description', 'N/A')[:100]}...")
                
                # Check for accounts endpoints
                paths = schema.get('paths', {})
                base_path = schema.get('basePath', '')
                accounts_paths = [path for path in paths.keys() if 'country-codes' in path or 'register' in path or 'verify' in path or 'login' in path or 'profile' in path or 'status' in path]
                print(f"   - Accounts API Endpoints: {len(accounts_paths)} found")
                
                # Show some endpoint examples
                for path in accounts_paths[:5]:  # Show first 5
                    full_path = f"{base_path}{path}"
                    print(f"     - {full_path}")
                
                # Check if all our endpoints are documented
                expected_endpoints = [
                    '/country-codes/',
                    '/register/',
                    '/verify-email/',
                    '/verify-phone/',
                    '/login/',
                    '/google-login/',
                    '/facebook-login/',
                    '/resend-verification/',
                    '/profile/',
                    '/status/'
                ]
                
                missing_endpoints = []
                for endpoint in expected_endpoints:
                    if endpoint not in paths:
                        missing_endpoints.append(endpoint)
                
                if missing_endpoints:
                    print(f"   - Missing endpoints: {len(missing_endpoints)}")
                    for endpoint in missing_endpoints:
                        print(f"     - {endpoint}")
                else:
                    print("   - All expected endpoints are documented! ✅")
                
                # Show the full URLs that would be used
                print(f"   - Base URL: {base_path}")
                print(f"   - Full example URLs:")
                for path in accounts_paths[:3]:  # Show first 3 full URLs
                    full_url = f"http://localhost:8000{base_path}{path}"
                    print(f"     - {full_url}")
                
            except yaml.YAMLError as e:
                print(f"❌ API Schema: YAML parsing error - {e}")
        else:
            print(f"❌ API Schema: Status {response.status_code}")
    except Exception as e:
        print(f"❌ API Schema: Error - {e}")
    
    print("\n" + "=" * 50)
    print("Swagger Documentation Test Complete!")
    print("\nTo view the documentation:")
    print(f"1. Swagger UI: {base_url}/swagger/")
    print(f"2. ReDoc: {base_url}/redoc/")
    print(f"3. API Schema: {base_url}/swagger.json (YAML format)")

def test_api_endpoints():
    """Test that API endpoints are working"""
    base_url = "http://localhost:8000/api/v1/auth/api"
    
    print("\nTesting API Endpoints...")
    print("=" * 50)
    
    # Test country codes endpoint
    try:
        response = requests.get(f"{base_url}/country-codes/")
        if response.status_code == 200:
            data = response.json()
            print("✅ Country Codes API: Working")
            print(f"   - Response format: {list(data.keys())}")
            print(f"   - Countries found: {data.get('count', 0)}")
        else:
            print(f"❌ Country Codes API: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Country Codes API: Error - {e}")
    
    # Test registration endpoint (should fail without data, but endpoint should exist)
    try:
        response = requests.post(f"{base_url}/register/", json={})
        if response.status_code == 400:  # Expected for empty data
            print("✅ Registration API: Endpoint accessible")
            print("   - Validation working correctly")
        else:
            print(f"⚠️  Registration API: Unexpected status {response.status_code}")
    except Exception as e:
        print(f"❌ Registration API: Error - {e}")

if __name__ == "__main__":
    print("Campix AI - Swagger Documentation Test")
    print("Make sure the Django server is running on localhost:8000")
    print()
    
    try:
        test_swagger_endpoints()
        test_api_endpoints()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the server.")
        print("Make sure the Django server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}") 