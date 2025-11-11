#!/usr/bin/env python3
"""
Test Email Template Selection

Tests the /api/select-email endpoint in isolation to verify
correct template selection based on user profile and telemetry.

Usage:
    python -m mvp.scripts.test_selection
"""

import json
import requests
from pathlib import Path

BASE_URL = "http://localhost:8080"
DATA_DIR = Path(__file__).parent.parent / "data"


def load_users():
    """Load users from data file"""
    users_file = DATA_DIR / "users.json"
    try:
        with open(users_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading users: {e}")
        return []


def load_telemetry():
    """Load telemetry data from data file"""
    telemetry_file = DATA_DIR / "telemetry.json"
    try:
        with open(telemetry_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading telemetry: {e}")
        return {}


def get_user_telemetry(user_id, telemetry_data):
    """Get telemetry for a specific user, with fallback defaults"""
    if user_id in telemetry_data:
        return telemetry_data[user_id]
    else:
        # Return default telemetry for users without history
        return {
            "previous_clicks": 0,
            "avg_read_seconds": 30.0,
            "last_template_ids": []
        }


def test_selection_for_user(user, telemetry=None):
    """Test template selection for a specific user"""

    if telemetry is None:
        telemetry = {
            "previous_clicks": 0,
            "avg_read_seconds": 30.0,
            "last_template_ids": []
        }

    print("\n" + "="*80)
    print(f"Testing selection for: {user['name']} ({user['job_title']})")
    print("="*80)

    payload = {
        "user": {
            "id": user["id"],
            "name": user["name"],
            "job_title": user.get("job_title", ""),
            "department": user.get("department", "")
        },
        "telemetry": telemetry
    }

    print("\n📤 Request:")
    print(json.dumps(payload, indent=2))

    try:
        response = requests.post(f"{BASE_URL}/api/select-email", json=payload)

        if response.status_code == 200:
            data = response.json()

            print("\n✅ SUCCESS - Template Selected:")
            print(f"   Template ID: {data['template_id']}")
            print(f"   Subject: {data['subject']}")

            # Show full email body (markdown)
            print(f"\n📧 Full Email Body (Markdown):")
            print("="*80)
            body_md = data.get('body_md', '')
            if body_md:
                print(body_md)
            else:
                print("(No body content available)")
            print("="*80)

            # Show substitutions
            substitutions = data.get('substitutions', {})
            if substitutions:
                print(f"\n🎯 Personalization Substitutions:")
                for key, value in substitutions.items():
                    print(f"   {{{{{key}}}}} → {value}")

            # Show rationale if available
            rationale = data.get('rationale')
            if rationale:
                print(f"\n💡 LLM Selection Rationale:")
                print(f"   {rationale}")

            return data
        else:
            print(f"\n❌ FAILED: Status {response.status_code}")
            print(f"   Response: {response.text}")
            return None

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return None


def test_multiple_scenarios():
    """Test different user scenarios"""

    print("\n" + "🎣"*40)
    print("  Email Selection Testing")
    print("🎣"*40)

    # Load real users and telemetry
    users = load_users()
    telemetry_data = load_telemetry()

    if not users:
        print("\n⚠️  No users found in data/users.json")
        print("Using sample user...")
        users = [{
            "id": "test_001",
            "name": "Test User",
            "job_title": "Finance Manager",
            "department": "Finance"
        }]

    print(f"\n📊 Loaded {len(users)} users and {len(telemetry_data)} telemetry records")

    # Test 1: First user with their real telemetry
    print("\n\n📋 SCENARIO 1: User with real telemetry data")
    print("-"*80)
    user_telemetry = get_user_telemetry(users[0]["id"], telemetry_data)
    print(f"   Telemetry: {user_telemetry['previous_clicks']} clicks, "
          f"{len(user_telemetry['last_template_ids'])} templates seen")
    test_selection_for_user(users[0], user_telemetry)

    # Test 2: Same user but with zero telemetry (simulate new user)
    if len(users) > 0:
        print("\n\n📋 SCENARIO 2: Same user, but as if new (no history)")
        print("-"*80)
        zero_telemetry = {
            "previous_clicks": 0,
            "avg_read_seconds": 0.0,
            "last_template_ids": []
        }
        test_selection_for_user(users[0], zero_telemetry)

    # Test 3: Different user if available
    if len(users) > 1:
        print("\n\n📋 SCENARIO 3: Different user/role")
        print("-"*80)
        user2_telemetry = get_user_telemetry(users[1]["id"], telemetry_data)
        print(f"   Telemetry: {user2_telemetry['previous_clicks']} clicks, "
              f"{len(user2_telemetry['last_template_ids'])} templates seen")
        test_selection_for_user(users[1], user2_telemetry)

    print("\n" + "="*80)
    print("✅ Selection testing complete!")
    print("="*80 + "\n")


if __name__ == "__main__":
    test_multiple_scenarios()
