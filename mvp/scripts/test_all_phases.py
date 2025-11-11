#!/usr/bin/env python3
"""
Comprehensive Phase 1-4 Testing

Tests the complete MVP implementation:
- Phase 1: SendGrid integration
- Phase 2: Email sending & tracking endpoints
- Phase 3: Data persistence
- Phase 4: Templates with tracking & landing page

Usage:
    python -m mvp.scripts.test_all_phases
"""

import os
import sys
import json
import requests
import time
from pathlib import Path

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env")
except:
    pass

BASE_URL = "http://localhost:8080"
DATA_DIR = Path("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/mvp/data")


def load_test_user():
    """Load first user from users.json for testing"""
    users_file = DATA_DIR / "users.json"
    try:
        with open(users_file, 'r') as f:
            users = json.load(f)
            if users:
                user = users[0]
                print(f"   Using test user: {user['name']} ({user['job_title']})")
                return user
    except Exception as e:
        print(f"   ⚠️  Could not load users.json: {e}")

    # Fallback to default test user
    print("   Using fallback test user")
    return {
        "id": "phase_test_user",
        "name": "Test User",
        "email": "test@example.com",
        "job_title": "Finance Manager",
        "department": "Finance",
        "company_name": "Test Corp"
    }


def print_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_step(step_num, total, description):
    print(f"\n[{step_num}/{total}] {description}")
    print("-" * 80)


def test_phase_1_sendgrid():
    """Phase 1: SendGrid Integration"""
    print_header("PHASE 1: SendGrid Integration")

    # Check environment variables
    api_key = os.getenv("SENDGRID_API_KEY")
    from_email = os.getenv("SENDGRID_FROM_EMAIL")
    sandbox_mode = os.getenv("SENDGRID_SANDBOX_MODE", "false").lower() == "true"

    print(f"✓ API Key configured: {api_key[:15]}..." if api_key else "✗ No API key")
    print(f"✓ From Email: {from_email}")
    print(f"✓ Sandbox Mode: {sandbox_mode}")

    if not api_key or api_key == "YOUR_SENDGRID_API_KEY_HERE":
        print("\n⚠️  SendGrid not configured - will use mock mode")
        return False

    return True


def test_phase_2_endpoints():
    """Phase 2: API Endpoints"""
    print_header("PHASE 2: New API Endpoints")

    results = []

    # Load test user from data file
    test_user = load_test_user()

    # Test 1: Select email template
    print_step(1, 6, "Testing POST /api/select-email")
    try:
        response = requests.post(f"{BASE_URL}/api/select-email", json={
            "user": {
                "id": test_user["id"],
                "name": test_user["name"],
                "job_title": test_user["job_title"]
            },
            "telemetry": {
                "previous_clicks": 0,
                "avg_read_seconds": 30.0,
                "last_template_ids": []
            }
        })
        if response.status_code == 200:
            data = response.json()
            template_id = data.get("template_id")
            print(f"✅ SUCCESS: Selected template {template_id}")
            print(f"   Subject: {data.get('subject', 'N/A')[:60]}...")
            results.append(("select-email", True, data))
        else:
            print(f"❌ FAILED: Status {response.status_code}")
            results.append(("select-email", False, None))
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results.append(("select-email", False, None))

    # Test 2: Send email
    print_step(2, 6, "Testing POST /api/send-email")
    try:
        selected_template = results[0][2] if results[0][1] else None
        if not selected_template:
            print("⚠️  Skipping (no template selected)")
            results.append(("send-email", False, None))
        else:
            # Simple HTML body for testing
            body_html = f"""
            <html>
            <body>
                <h2>{selected_template['subject']}</h2>
                <p>This is a test email for Phase 2-4 validation.</p>
                <p>Click here to verify: {{{{tracking_link}}}}</p>
            </body>
            </html>
            """

            response = requests.post(f"{BASE_URL}/api/send-email", json={
                "user_id": test_user["id"],
                "recipient_email": test_user.get("email", os.getenv("SENDGRID_FROM_EMAIL", "test@example.com")),
                "template_id": selected_template["template_id"],
                "subject": selected_template["subject"],
                "body_html": body_html
            })

            if response.status_code == 200:
                data = response.json()
                email_id = data.get("email_id")
                print(f"✅ SUCCESS: Email sent!")
                print(f"   Email ID: {email_id}")
                print(f"   Method: {data['send_result']['method']}")
                print(f"   Status: {data['send_result'].get('status_code', 'N/A')}")
                results.append(("send-email", True, data))
            else:
                print(f"❌ FAILED: Status {response.status_code}")
                print(f"   Error: {response.text[:200]}")
                results.append(("send-email", False, None))
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results.append(("send-email", False, None))

    # Test 3: Track email open
    print_step(3, 6, "Testing GET /track/{email_id}/open")
    try:
        email_data = results[1][2] if len(results) > 1 and results[1][1] else None
        if not email_data:
            print("⚠️  Skipping (no email sent)")
            results.append(("track-open", False, None))
        else:
            email_id = email_data["email_id"]
            response = requests.get(f"{BASE_URL}/track/{email_id}/open")

            if response.status_code == 200 and response.headers.get("content-type") == "image/gif":
                print(f"✅ SUCCESS: Open tracked!")
                print(f"   Content-Type: {response.headers.get('content-type')}")
                print(f"   Content-Length: {len(response.content)} bytes")
                results.append(("track-open", True, {"email_id": email_id}))
            else:
                print(f"❌ FAILED: Status {response.status_code}")
                results.append(("track-open", False, None))
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results.append(("track-open", False, None))

    # Test 4: Track email click (don't follow redirect)
    print_step(4, 6, "Testing GET /track/{email_id}/click")
    try:
        email_data = results[1][2] if len(results) > 1 and results[1][1] else None
        if not email_data:
            print("⚠️  Skipping (no email sent)")
            results.append(("track-click", False, None))
        else:
            email_id = email_data["email_id"]
            response = requests.get(f"{BASE_URL}/track/{email_id}/click", allow_redirects=False)

            if response.status_code in [302, 303, 307]:
                redirect_url = response.headers.get("location")
                print(f"✅ SUCCESS: Click tracked!")
                print(f"   Redirect: {redirect_url}")
                results.append(("track-click", True, {"email_id": email_id, "redirect": redirect_url}))
            else:
                print(f"❌ FAILED: Status {response.status_code}")
                results.append(("track-click", False, None))
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results.append(("track-click", False, None))

    # Test 5: User dashboard
    print_step(5, 6, "Testing GET /api/user/{user_id}/dashboard")
    try:
        response = requests.get(f"{BASE_URL}/api/user/{test_user['id']}/dashboard")

        if response.status_code == 200:
            data = response.json()
            stats = data.get("stats", {})
            print(f"✅ SUCCESS: Dashboard retrieved!")
            print(f"   Total Sent: {stats.get('total_sent', 0)}")
            print(f"   Click Rate: {stats.get('click_rate', 0):.1f}%")
            print(f"   Risk Score: {data.get('risk_score', 'N/A')}")
            results.append(("dashboard", True, data))
        else:
            print(f"❌ FAILED: Status {response.status_code}")
            results.append(("dashboard", False, None))
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results.append(("dashboard", False, None))

    # Test 6: Module completion
    print_step(6, 6, "Testing POST /api/module/{module_id}/complete")
    try:
        response = requests.post(f"{BASE_URL}/api/module/url-inspection/complete", json={
            "user_id": test_user["id"],
            "module_id": "url-inspection",
            "section_ids": ["basics", "red-flags"],
            "score": 92.5,
            "time_spent_seconds": 480
        })

        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS: Module completion recorded!")
            print(f"   Message: {data.get('message', 'N/A')}")
            print(f"   Score: {data['completion']['score']}%")
            results.append(("module-complete", True, data))
        else:
            print(f"❌ FAILED: Status {response.status_code}")
            results.append(("module-complete", False, None))
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results.append(("module-complete", False, None))

    return results


def test_phase_3_persistence():
    """Phase 3: Data Persistence"""
    print_header("PHASE 3: Data Persistence")

    data_dir = Path("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/mvp/data")

    files_to_check = [
        ("users.json", "User profiles"),
        ("telemetry.json", "User telemetry"),
        ("assignments.json", "Module assignments"),
        ("sent_emails.json", "Sent email tracking"),
        ("events.jsonl", "Event audit log")
    ]

    results = []
    for filename, description in files_to_check:
        filepath = data_dir / filename
        exists = filepath.exists()
        size = filepath.stat().st_size if exists else 0

        status = "✅" if exists else "❌"
        print(f"{status} {description:25} ({filename})")
        if exists:
            print(f"   Size: {size:,} bytes")

        results.append((filename, exists))

    # Check sent_emails.json structure
    print("\n📧 Checking sent_emails.json structure...")
    sent_emails_path = data_dir / "sent_emails.json"
    if sent_emails_path.exists():
        try:
            import json
            with open(sent_emails_path) as f:
                sent_emails = json.load(f)

            if sent_emails:
                email_id = list(sent_emails.keys())[0]
                email = sent_emails[email_id]
                print(f"✓ Sample email ID: {email_id}")
                print(f"✓ Has user_id: {'user_id' in email}")
                print(f"✓ Has template_id: {'template_id' in email}")
                print(f"✓ Has tracking_urls: {'tracking_urls' in email}")
                print(f"✓ Has timestamps: sent={bool(email.get('sent_at'))}, opened={bool(email.get('opened_at'))}, clicked={bool(email.get('clicked_at'))}")
        except Exception as e:
            print(f"⚠️  Error reading file: {e}")

    return results


def test_phase_4_templates_landing():
    """Phase 4: Templates & Landing Page"""
    print_header("PHASE 4: Templates & Landing Page")

    # Test 1: Check templates have tracking links
    print_step(1, 2, "Checking templates for {{tracking_link}} placeholders")

    templates_dir = Path("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/mvp/templates")
    template_files = list(templates_dir.glob("emailtemplate*.md"))

    tracking_results = []
    for template_file in template_files:
        content = template_file.read_text()
        has_tracking = "{{tracking_link}}" in content
        count = content.count("{{tracking_link}}")

        status = "✅" if has_tracking else "⚠️ "
        print(f"{status} {template_file.name:30} - {count} tracking links")
        tracking_results.append((template_file.name, has_tracking, count))

    # Test 2: Test landing page
    print_step(2, 2, "Testing landing page rendering")

    try:
        # Get a recent email ID from sent_emails.json
        data_dir = Path("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/mvp/data")
        sent_emails_path = data_dir / "sent_emails.json"

        if sent_emails_path.exists():
            import json
            with open(sent_emails_path) as f:
                sent_emails = json.load(f)

            if sent_emails:
                email_id = list(sent_emails.keys())[0]
                print(f"Using email ID: {email_id}")

                response = requests.get(f"{BASE_URL}/landing?email_id={email_id}")

                if response.status_code == 200:
                    html = response.text
                    checks = [
                        ("Title present", "You Clicked a Phishing Link!" in html),
                        ("Red flags section", 'id="red-flags-list"' in html),
                        ("Modules section", 'id="modules-list"' in html),
                        ("User stats", 'id="click-rate"' in html),
                        ("CTA button", 'id="start-training"' in html),
                        ("CSS styling", '<style>' in html)
                    ]

                    print("✅ SUCCESS: Landing page rendered!")
                    for check_name, check_result in checks:
                        status = "✓" if check_result else "✗"
                        print(f"   {status} {check_name}")

                    return True
                else:
                    print(f"❌ FAILED: Status {response.status_code}")
                    return False
            else:
                print("⚠️  No sent emails found to test landing page")
                return False
        else:
            print("⚠️  sent_emails.json not found")
            return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "🎣" * 40)
    print("  DrPhish SaaS - Comprehensive Phase 1-4 Testing")
    print("🎣" * 40)

    print("\nThis test validates all MVP phases:")
    print("  Phase 1: SendGrid Integration")
    print("  Phase 2: Email Sending & Tracking Endpoints (5 endpoints)")
    print("  Phase 3: Data Persistence (JSON storage)")
    print("  Phase 4: Templates with Tracking & Landing Page")

    time.sleep(2)

    # Phase 1
    phase1_ok = test_phase_1_sendgrid()

    # Phase 2
    phase2_results = test_phase_2_endpoints()
    phase2_ok = all(result[1] for result in phase2_results)

    # Phase 3
    phase3_results = test_phase_3_persistence()
    phase3_ok = all(result[1] for result in phase3_results)

    # Phase 4
    phase4_ok = test_phase_4_templates_landing()

    # Final summary
    print_header("TEST SUMMARY")

    print(f"\n{'PHASE':<30} {'STATUS':<15} {'DETAILS'}")
    print("-" * 80)

    phase1_status = "✅ PASS" if phase1_ok else "⚠️  MOCK MODE"
    print(f"{'Phase 1: SendGrid':<30} {phase1_status:<15} SendGrid configured")

    phase2_passed = sum(1 for r in phase2_results if r[1])
    phase2_total = len(phase2_results)
    phase2_status = "✅ PASS" if phase2_ok else f"⚠️  {phase2_passed}/{phase2_total}"
    print(f"{'Phase 2: API Endpoints':<30} {phase2_status:<15} {phase2_passed}/{phase2_total} endpoints working")

    phase3_passed = sum(1 for r in phase3_results if r[1])
    phase3_total = len(phase3_results)
    phase3_status = "✅ PASS" if phase3_ok else f"⚠️  {phase3_passed}/{phase3_total}"
    print(f"{'Phase 3: Data Persistence':<30} {phase3_status:<15} {phase3_passed}/{phase3_total} files present")

    phase4_status = "✅ PASS" if phase4_ok else "❌ FAIL"
    print(f"{'Phase 4: Templates & Landing':<30} {phase4_status:<15} Templates + landing page")

    print("\n" + "=" * 80)

    all_passed = phase2_ok and phase3_ok and phase4_ok

    if all_passed:
        print("\n🎉 ALL PHASES PASSED!")
        print("\nMVP is ready for:")
        print("  ✓ Real email sending (disable sandbox mode)")
        print("  ✓ Live phishing simulations")
        print("  ✓ User tracking and analytics")
        print("  ✓ LangGraph-powered training assignments")
        print("  ✓ Educational landing pages")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("\nPlease review the failures above")

    print("\n" + "=" * 80 + "\n")

    return 0 if all_passed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
