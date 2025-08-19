"""
Test file for Session Management API
This file demonstrates how to use the session management endpoints
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/accounts"
ACCESS_TOKEN = "your-jwt-access-token-here"  # Replace with actual token

# Headers for authenticated requests
headers = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json"
}


def test_get_sessions():
    """Test getting user sessions"""
    print("=== Testing Get User Sessions ===")
    
    response = requests.get(f"{BASE_URL}/sessions/", headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        data = response.json()
        sessions = data.get('data', [])
        print(f"\nFound {len(sessions)} active sessions:")
        
        for session in sessions:
            print(f"  - {session['browser_display']} ({session['location_display']})")
            print(f"    IP: {session['ip_address']}")
            print(f"    Activity: {session['activity_status']}")
            print(f"    Current: {'Yes' if session['is_current_session'] else 'No'}")
            print()
    
    return response


def test_logout_session(session_id):
    """Test logging out a specific session"""
    print(f"=== Testing Logout Session {session_id} ===")
    
    payload = {
        "session_id": session_id
    }
    
    response = requests.post(
        f"{BASE_URL}/sessions/logout/",
        headers=headers,
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response


def test_logout_all_sessions():
    """Test logging out all sessions except current"""
    print("=== Testing Logout All Sessions ===")
    
    payload = {
        "confirm": True
    }
    
    response = requests.post(
        f"{BASE_URL}/sessions/logout-all/",
        headers=headers,
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response


def main():
    """Main test function"""
    print("Session Management API Tests")
    print("=" * 50)
    
    # Test 1: Get all sessions
    response = test_get_sessions()
    
    if response.status_code == 200:
        data = response.json()
        sessions = data.get('data', [])
        
        if sessions:
            # Test 2: Logout a specific session (not the current one)
            non_current_sessions = [s for s in sessions if not s['is_current_session']]
            
            if non_current_sessions:
                session_to_logout = non_current_sessions[0]['id']
                test_logout_session(session_to_logout)
                
                # Test 3: Logout all sessions
                test_logout_all_sessions()
            else:
                print("\nNo non-current sessions found to test logout functionality")
        else:
            print("\nNo sessions found")
    else:
        print(f"Failed to get sessions: {response.status_code}")


if __name__ == "__main__":
    main() 