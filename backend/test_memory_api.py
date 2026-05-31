"""
Integration test for PetPal backend memory API endpoints.

Run this script to verify that the memory system is working correctly.
"""

__test__ = False

import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8765"


def test_health():
    """Test health endpoint."""
    print("Testing /health...")
    try:
        resp = requests.get(f"{BASE_URL}/health", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  ✓ Health check passed: {data}")
            return True
        else:
            print(f"  ✗ Health check failed: {resp.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("  ✗ Backend not running. Start with: cd backend && python main.py")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def test_memory_stats(pet_id="cat_tsundere_01"):
    """Test memory stats endpoint."""
    print(f"\nTesting /api/memory/stats/{pet_id}...")
    try:
        resp = requests.get(f"{BASE_URL}/api/memory/stats/{pet_id}", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  ✓ Memory stats: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"  ✗ Failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def test_memory_episodes(pet_id="cat_tsundere_01"):
    """Test memory episodes endpoint."""
    print(f"\nTesting /api/memory/episodes/{pet_id}?limit=5...")
    try:
        resp = requests.get(f"{BASE_URL}/api/memory/episodes/{pet_id}", params={"limit": 5}, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  ✓ Episodes count: {len(data)}")
            if data:
                print(f"    Latest: {data[0].get('summary', 'N/A')[:50]}...")
            return True
        else:
            print(f"  ✗ Failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def test_memory_facts(pet_id="cat_tsundere_01"):
    """Test memory facts endpoint."""
    print(f"\nTesting /api/memory/facts/{pet_id}?limit=10...")
    try:
        resp = requests.get(f"{BASE_URL}/api/memory/facts/{pet_id}", params={"limit": 10}, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  ✓ Facts count: {len(data)}")
            if data:
                for fact in data[:3]:
                    print(f"    - {fact.get('fact', 'N/A')[:60]}")
            return True
        else:
            print(f"  ✗ Failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def test_user_profile(pet_id="cat_tsundere_01"):
    """Test user profile endpoint."""
    print(f"\nTesting /api/memory/profile/{pet_id}...")
    try:
        resp = requests.get(f"{BASE_URL}/api/memory/profile/{pet_id}", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  ✓ User profile: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"  ✗ Failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def test_audit_log(pet_id="cat_tsundere_01"):
    """Test audit log endpoint."""
    print(f"\nTesting /api/memory/audit/{pet_id}?limit=10...")
    try:
        resp = requests.get(f"{BASE_URL}/api/memory/audit/{pet_id}", params={"limit": 10}, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"  ✓ Audit log entries: {len(data)}")
            if data:
                for entry in data[:3]:
                    print(f"    - [{entry.get('operation')}] {entry.get('table_name')} at {entry.get('timestamp')}")
            return True
        else:
            print(f"  ✗ Failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("PetPal Backend Integration Tests")
    print("=" * 60)

    results = []

    # Test health first
    if not test_health():
        print("\n✗ Backend is not running. Please start the backend first.")
        sys.exit(1)

    # Test all memory endpoints
    results.append(test_memory_stats())
    results.append(test_memory_episodes())
    results.append(test_memory_facts())
    results.append(test_user_profile())
    results.append(test_audit_log())

    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")

    if passed == total:
        print("✓ All tests passed!")
        sys.exit(0)
    else:
        print("✗ Some tests failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
