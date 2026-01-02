"""
Unit tests for the Hotel Recommender
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend/ai_service'))

from recommender import HotelRecommender
from models import RecommendationRequest, BudgetLevel, StarRating, HotelFacility, MoroccanCity


class TestHotelRecommender:
    """Test cases for HotelRecommender"""
    
    def setup_method(self):
        """Setup before each test"""
        with patch('recommender.DatabaseManager') as mock_db:
            self.mock_db_instance = Mock()
            mock_db.return_value = self.mock_db_instance
            mock_db.return_value.connect.return_value = True
            
            # Mock sample hotel data
            self.sample_hotels = [
                {
                    'hotel_id': 1,
                    'hotel_name': 'Test Hotel 1',
                    'city': 'Casablanca',
                    'country': 'Morocco',
                    'star_rating': 'FourStar',
                    'price_category': 'Premium',
                    'facilities': ['WiFi', 'Pool', 'Gym'],
                    'distance_to_stadium': 2.5
                },
                {
                    'hotel_id': 2,
                    'hotel_name': 'Test Hotel 2',
                    'city': 'Casablanca',
                    'country': 'Morocco',
                    'star_rating': 'FiveStar',
                    'price_category': 'Luxury',
                    'facilities': ['WiFi', 'Pool', 'Spa', 'Restaurant'],
                    'distance_to_stadium': 1.8
                }
            ]
            
            mock_db.return_value.get_all_hotels.return_value = self.sample_hotels
            self.recommender = HotelRecommender()
    
    def test_create_user_profile(self):
        """Test user profile creation"""
        request = RecommendationRequest(
            city=MoroccanCity.CASABLANCA,
            budget=BudgetLevel.MEDIUM,
            preferred_stars=StarRating.FOUR_STAR,
            preferred_facilities=[HotelFacility.WIFI, HotelFacility.POOL]
        )
        
        profile = self.recommender.create_user_profile(request)
        
        assert profile['city'] == 'Casablanca'
        assert 'budget_preference' in profile
        assert 'facilities' in profile
        assert len(profile['facilities']) == len(self.recommender.all_facilities)
    
    def test_filter_hotels_by_city(self):
        """Test city filtering"""
        # Test with existing city
        casablanca_hotels = self.recommender.filter_hotels_by_city('Casablanca')
        assert len(casablanca_hotels) == 2
        assert all(hotel['city'] == 'Casablanca' for hotel in casablanca_hotels)
        
        # Test with non-existing city
        no_hotels = self.recommender.filter_hotels_by_city('UnknownCity')
        assert len(no_hotels) == 0
    
    def test_create_hotel_vector(self):
        """Test hotel vector creation"""
        hotel = self.sample_hotels[0]
        vector = self.recommender.create_hotel_vector(hotel)
        
        assert isinstance(vector, np.ndarray)
        assert vector.shape[0] > 0
        
        # Check that facilities are properly encoded
        wifi_index = self.recommender.all_facilities.index('WiFi')
        pool_index = self.recommender.all_facilities.index('Pool')
        gym_index = self.recommender.all_facilities.index('Gym')
        
        assert vector[wifi_index] > 0
        assert vector[pool_index] > 0
        assert vector[gym_index] > 0
    
    def test_calculate_similarity(self):
        """Test cosine similarity calculation"""
        vector1 = np.array([1, 2, 3, 4, 5])
        vector2 = np.array([1, 2, 3, 4, 5])
        
        similarity = self.recommender.calculate_similarity(vector1, vector2)
        assert abs(similarity - 1.0) < 0.0001  # Should be exactly 1 for identical vectors
        
        # Test with orthogonal vectors
        vector3 = np.array([1, 0, 0, 0, 0])
        vector4 = np.array([0, 1, 0, 0, 0])
        
        similarity = self.recommender.calculate_similarity(vector3, vector4)
        assert abs(similarity - 0.0) < 0.0001  # Should be 0 for orthogonal vectors
    
    @patch('recommender.GPTExplainer')
    def test_recommend_hotels(self, mock_gpt):
        """Test the main recommendation function"""
        # Mock GPT explainer
        mock_gpt_instance = Mock()
        mock_gpt.return_value = mock_gpt_instance
        mock_gpt_instance.generate_explanation.return_value = "Test explanation"
        
        request = RecommendationRequest(
            city=MoroccanCity.CASABLANCA,
            budget=BudgetLevel.MEDIUM,
            preferred_stars=StarRating.FOUR_STAR,
            preferred_facilities=[HotelFacility.WIFI, HotelFacility.POOL]
        )
        
        recommendations = self.recommender.recommend_hotels(request)
        
        # Should return recommendations
        assert len(recommendations) > 0
        
        # Each recommendation should have required fields
        for rec in recommendations:
            assert 'hotel_name' in rec
            assert 'city' in rec
            assert 'similarity_score' in rec
            assert 'explanation' in rec
            assert 'distance_to_stadium' in rec
        
        # Should be sorted by similarity score (descending)
        scores = [rec['similarity_score'] for rec in recommendations]
        assert all(scores[i] >= scores[i+1] for i in range(len(scores)-1))
    
    def test_recommend_hotels_no_match(self):
        """Test recommendation with no matching hotels"""
        request = RecommendationRequest(
            city=MoroccanCity.RABAT,  # No hotels in Rabat in our sample
            budget=BudgetLevel.MEDIUM,
            preferred_stars=StarRating.FOUR_STAR,
            preferred_facilities=[HotelFacility.WIFI, HotelFacility.POOL]
        )
        
        recommendations = self.recommender.recommend_hotels(request)
        assert len(recommendations) == 0
    
    def test_budget_mapping(self):
        """Test budget level mapping"""
        assert self.recommender.budget_mapping[BudgetLevel.LOW] == ['Economy']
        assert self.recommender.budget_mapping[BudgetLevel.MEDIUM] == ['Standard', 'Premium']
        assert self.recommender.budget_mapping[BudgetLevel.HIGH] == ['Luxury', 'Premium']
    
    def test_star_weights(self):
        """Test star rating weights"""
        assert self.recommender.star_weights[StarRating.THREE_STAR] == 0.8
        assert self.recommender.star_weights[StarRating.FOUR_STAR] == 1.0
        assert self.recommender.star_weights[StarRating.FIVE_STAR] == 1.2


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_facilities(self):
        """Test with empty facilities list"""
        with patch('recommender.DatabaseManager'):
            recommender = HotelRecommender()
            
            request = RecommendationRequest(
                city=MoroccanCity.CASABLANCA,
                budget=BudgetLevel.MEDIUM,
                preferred_stars=StarRating.FOUR_STAR,
                preferred_facilities=[]  # Empty facilities
            )
            
            # Should not crash
            recommendations = recommender.recommend_hotels(request)
            assert isinstance(recommendations, list)
    
    def test_invalid_city(self):
        """Test with invalid city - should be caught by Pydantic"""
        with pytest.raises(ValueError):
            # This should fail during request creation
            request = RecommendationRequest(
                city="InvalidCity",  # Not in MoroccanCity enum
                budget=BudgetLevel.MEDIUM,
                preferred_stars=StarRating.FOUR_STAR,
                preferred_facilities=[HotelFacility.WIFI]
            )
    
    @patch('recommender.DatabaseManager')
    def test_database_connection_failure(self, mock_db):
        """Test handling of database connection failure"""
        mock_db.return_value.connect.return_value = False
        
        # Should still create recommender with sample data
        recommender = HotelRecommender()
        assert recommender.hotels is not None
        assert len(recommender.hotels) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])