#!/usr/bin/env python3
"""
Test the backend API directly
"""

import requests
import json
import sys

def test_backend():
    """Test the backend API endpoints"""
    
    base_url = "http://localhost:8000"
    
    print("🧪 Testing FanZone Morocco Backend API")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test 2: Get cities
    print("\n2. Testing get cities...")
    try:
        response = requests.get(f"{base_url}/api/cities", timeout=5)
        print(f"   Status: {response.status_code}")
        cities = response.json().get('cities', [])
        print(f"   Cities: {', '.join(cities)}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test 3: Test recommendation
    print("\n3. Testing hotel recommendation...")
    test_data = {
        "city": "Casablanca",
        "budget": "medium",
        "preferred_stars": "FourStar",
        "preferred_facilities": ["WiFi", "Pool", "Gym"]
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/recommend-hotels",
            json=test_data,
            timeout=10
        )
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            recommendations = data.get('recommendations', [])
            print(f"   ✅ Success! Got {len(recommendations)} recommendations")
            
            for i, hotel in enumerate(recommendations, 1):
                print(f"\n   🏨 Recommendation {i}:")
                print(f"      Name: {hotel['hotel_name']}")
                print(f"      Score: {hotel['similarity_score']:.2%}")
                print(f"      Stars: {hotel['star_rating']}")
                print(f"      Price: {hotel['price_category']}")
                print(f"      Distance: {hotel['distance_to_stadium']}km")
                print(f"      Facilities: {', '.join(hotel['facilities'][:3])}...")
        else:
            print(f"   ❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 50)
    print("✅ All tests passed! Backend is working correctly.")
    return True

if __name__ == "__main__":
    print("Starting backend tests...")
    print("Make sure the backend is running on http://localhost:8000")
    print()
    
    success = test_backend()
    
    if success:
        print("\n🎉 Backend is ready! You can now:")
        print("1. Open frontend: http://localhost:3000")
        print("2. View API docs: http://localhost:8000/docs")
        print("3. Test different search combinations")
    else:
        print("\n❌ Backend tests failed. Please check the error messages above.")
        sys.exit(1)