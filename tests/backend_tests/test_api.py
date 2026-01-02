"""
API endpoint tests for FastAPI application
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend/ai_service'))

from main import app
from models import RecommendationRequest, MoroccanCity, BudgetLevel, StarRating, HotelFacility


client = TestClient(app)


class TestHealthEndpoints:
    """Test health and info endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
    
    def test_get_cities(self):
        """Test cities endpoint"""
        response = client.get("/api/cities")
        assert response.status_code == 200
        data = response.json()
        assert "cities" in data
        assert len(data["cities"]) == 6
        assert "Casablanca" in data["cities"]
        assert "Marrakech" in data["cities"]


class TestRecommendationEndpoint:
    """Test recommendation endpoint"""
    
    def test_valid_recommendation_request(self):
        """Test valid recommendation request"""
        request_data = {
            "city": "Casablanca",
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi", "Pool", "Gym"]
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "recommendations" in data
        assert "user_profile" in data
        assert isinstance(data["recommendations"], list)
        
        # Should return at most 5 recommendations
        assert len(data["recommendations"]) <= 5
        
        # Check recommendation structure
        if data["recommendations"]:
            recommendation = data["recommendations"][0]
            assert "hotel_id" in recommendation
            assert "hotel_name" in recommendation
            assert "city" in recommendation
            assert "star_rating" in recommendation
            assert "facilities" in recommendation
            assert "distance_to_stadium" in recommendation
            assert "similarity_score" in recommendation
            assert "price_category" in recommendation
            assert "explanation" in recommendation
    
    def test_recommendation_with_all_cities(self):
        """Test recommendation for all supported cities"""
        cities = ["Casablanca", "Rabat", "Marrakech", "Agadir", "Tangier", "Fes"]
        
        for city in cities:
            request_data = {
                "city": city,
                "budget": "medium",
                "preferred_stars": "FourStar",
                "preferred_facilities": ["WiFi", "Parking"]
            }
            
            response = client.post("/api/recommend-hotels", json=request_data)
            assert response.status_code == 200
    
    def test_recommendation_with_all_budgets(self):
        """Test recommendation for all budget levels"""
        budgets = ["low", "medium", "high"]
        
        for budget in budgets:
            request_data = {
                "city": "Casablanca",
                "budget": budget,
                "preferred_stars": "FourStar",
                "preferred_facilities": ["WiFi"]
            }
            
            response = client.post("/api/recommend-hotels", json=request_data)
            assert response.status_code == 200
    
    def test_recommendation_with_all_star_ratings(self):
        """Test recommendation for all star ratings"""
        star_ratings = ["ThreeStar", "FourStar", "FiveStar"]
        
        for stars in star_ratings:
            request_data = {
                "city": "Casablanca",
                "budget": "medium",
                "preferred_stars": stars,
                "preferred_facilities": ["WiFi", "Pool"]
            }
            
            response = client.post("/api/recommend-hotels", json=request_data)
            assert response.status_code == 200
    
    def test_recommendation_with_various_facilities(self):
        """Test recommendation with different facility combinations"""
        facility_combinations = [
            [],
            ["WiFi"],
            ["WiFi", "Pool"],
            ["WiFi", "Pool", "Gym", "Restaurant"],
            ["Spa", "AirportShuttle", "BusinessCenter"]
        ]
        
        for facilities in facility_combinations:
            request_data = {
                "city": "Casablanca",
                "budget": "medium",
                "preferred_stars": "FourStar",
                "preferred_facilities": facilities
            }
            
            response = client.post("/api/recommend-hotels", json=request_data)
            assert response.status_code == 200


class TestInvalidRequests:
    """Test error handling for invalid requests"""
    
    def test_missing_required_fields(self):
        """Test request with missing required fields"""
        # Missing city
        request_data = {
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi"]
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 422  # Validation error
    
    def test_invalid_city(self):
        """Test request with invalid city"""
        request_data = {
            "city": "InvalidCity",
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi"]
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_budget(self):
        """Test request with invalid budget"""
        request_data = {
            "city": "Casablanca",
            "budget": "invalid_budget",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi"]
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_star_rating(self):
        """Test request with invalid star rating"""
        request_data = {
            "city": "Casablanca",
            "budget": "medium",
            "preferred_stars": "SixStar",  # Invalid
            "preferred_facilities": ["WiFi"]
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 422
    
    def test_invalid_facility(self):
        """Test request with invalid facility"""
        request_data = {
            "city": "Casablanca",
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["InvalidFacility"]  # Invalid
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 422
    
    def test_empty_request(self):
        """Test empty request body"""
        response = client.post("/api/recommend-hotels", json={})
        assert response.status_code == 422
    
    def test_wrong_data_types(self):
        """Test request with wrong data types"""
        request_data = {
            "city": 123,  # Should be string
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi"]
        }
        
        response = client.post("/api/recommend-hotels", json=request_data)
        assert response.status_code == 422


class TestPerformance:
    """Test API performance"""
    
    def test_response_time(self):
        """Test that responses are returned quickly"""
        import time
        
        request_data = {
            "city": "Casablanca",
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi", "Pool"]
        }
        
        start_time = time.time()
        response = client.post("/api/recommend-hotels", json=request_data)
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        
        # Should respond within 2 seconds (adjust based on system)
        assert response_time < 2.0
    
    def test_concurrent_requests(self):
        """Test handling of multiple concurrent requests"""
        import threading
        import concurrent.futures
        
        request_data = {
            "city": "Casablanca",
            "budget": "medium",
            "preferred_stars": "FourStar",
            "preferred_facilities": ["WiFi"]
        }
        
        def make_request():
            response = client.post("/api/recommend-hotels", json=request_data)
            return response.status_code
        
        # Make 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(5)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # All requests should succeed
        assert all(result == 200 for result in results)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])