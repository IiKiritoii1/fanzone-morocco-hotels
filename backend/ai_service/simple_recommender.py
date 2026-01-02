"""
Simple recommender that works without vector dimension issues
"""

import numpy as np
from typing import List, Dict, Any
from .models import RecommendationRequest, HotelFacility, BudgetLevel, StarRating
from .gpt_explainer import GPTExplainer

class SimpleHotelRecommender:
    def __init__(self):
        self.gpt_explainer = GPTExplainer()
        self.hotels = self._create_sample_data()
        print(f"✓ Simple recommender loaded {len(self.hotels)} hotels")
    
    def _create_sample_data(self):
        """Create sample hotel data"""
        return [
            # Casablanca hotels
            {
                'hotel_id': 1,
                'hotel_name': 'Hotel Casablanca Royale',
                'city': 'Casablanca',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Premium',
                'facilities': ['WiFi', 'Pool', 'Gym', 'Restaurant', 'Parking'],
                'distance_to_stadium': 2.5
            },
            {
                'hotel_id': 2,
                'hotel_name': 'Atlas Hotel & Spa',
                'city': 'Casablanca',
                'country': 'Morocco',
                'star_rating': 'FiveStar',
                'price_category': 'Luxury',
                'facilities': ['WiFi', 'Pool', 'Gym', 'Spa', 'Restaurant', 'Bar', 'RoomService'],
                'distance_to_stadium': 5.1
            },
            {
                'hotel_id': 3,
                'hotel_name': 'Morocco Palace Hotel',
                'city': 'Casablanca',
                'country': 'Morocco',
                'star_rating': 'ThreeStar',
                'price_category': 'Standard',
                'facilities': ['WiFi', 'Parking', 'Restaurant'],
                'distance_to_stadium': 1.8
            },
            # Marrakech hotels
            {
                'hotel_id': 4,
                'hotel_name': 'Marrakech Oasis Resort',
                'city': 'Marrakech',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Standard',
                'facilities': ['WiFi', 'Pool', 'Restaurant', 'Parking'],
                'distance_to_stadium': 3.8
            },
            {
                'hotel_id': 5,
                'hotel_name': 'Royal Mirage Hotel',
                'city': 'Marrakech',
                'country': 'Morocco',
                'star_rating': 'FiveStar',
                'price_category': 'Luxury',
                'facilities': ['WiFi', 'Pool', 'Gym', 'Spa', 'Restaurant', 'Parking', 'Bar', 'RoomService'],
                'distance_to_stadium': 2.2
            },
            # Rabat hotels
            {
                'hotel_id': 6,
                'hotel_name': 'Rabat Capital Hotel',
                'city': 'Rabat',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Standard',
                'facilities': ['WiFi', 'Restaurant', 'Parking'],
                'distance_to_stadium': 1.5
            },
            {
                'hotel_id': 7,
                'hotel_name': 'Ocean View Resort',
                'city': 'Rabat',
                'country': 'Morocco',
                'star_rating': 'FiveStar',
                'price_category': 'Luxury',
                'facilities': ['WiFi', 'Pool', 'Spa', 'Restaurant', 'Bar'],
                'distance_to_stadium': 4.3
            },
            # Agadir hotels
            {
                'hotel_id': 8,
                'hotel_name': 'Agadir Beach Resort',
                'city': 'Agadir',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Premium',
                'facilities': ['WiFi', 'Pool', 'Gym', 'Restaurant'],
                'distance_to_stadium': 3.2
            },
            # Tangier hotels
            {
                'hotel_id': 9,
                'hotel_name': 'Tangier City Hotel',
                'city': 'Tangier',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Standard',
                'facilities': ['WiFi', 'Restaurant', 'Parking'],
                'distance_to_stadium': 2.3
            },
            # Fes hotels
            {
                'hotel_id': 10,
                'hotel_name': 'Fes Heritage Hotel',
                'city': 'Fes',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Premium',
                'facilities': ['WiFi', 'Pool', 'Restaurant', 'Spa'],
                'distance_to_stadium': 2.9
            }
        ]
    
    def calculate_score(self, hotel: Dict, user_prefs: Dict) -> float:
        """Calculate a simple matching score without vector math"""
        score = 0.0
        max_score = 0.0
        
        # 1. City match (must match)
        if hotel['city'] != user_prefs['city']:
            return 0.0
        
        # 2. Star rating match (40% weight)
        max_score += 0.4
        star_weights = {'ThreeStar': 0.8, 'FourStar': 1.0, 'FiveStar': 1.2}
        hotel_star_weight = star_weights.get(hotel['star_rating'], 1.0)
        user_star_weight = star_weights.get(user_prefs['preferred_stars'], 1.0)
        star_similarity = 1.0 - abs(hotel_star_weight - user_star_weight) / 0.4  # Normalize
        score += 0.4 * star_similarity
        
        # 3. Budget match (30% weight)
        max_score += 0.3
        budget_mapping = {
            'low': ['Economy'],
            'medium': ['Standard', 'Premium'],
            'high': ['Luxury', 'Premium']
        }
        acceptable_categories = budget_mapping.get(user_prefs['budget'], ['Standard'])
        if hotel['price_category'] in acceptable_categories:
            score += 0.3
        elif hotel['price_category'] == 'Economy' and user_prefs['budget'] == 'medium':
            score += 0.15  # Partial match
        elif hotel['price_category'] == 'Luxury' and user_prefs['budget'] == 'medium':
            score += 0.15  # Partial match
        
        # 4. Facilities match (20% weight)
        max_score += 0.2
        if user_prefs['preferred_facilities']:
            matched_facilities = set(hotel['facilities']) & set(user_prefs['preferred_facilities'])
            facility_score = len(matched_facilities) / len(user_prefs['preferred_facilities'])
            score += 0.2 * facility_score
        else:
            score += 0.1  # Default score if no facilities specified
        
        # 5. Distance penalty (10% weight)
        max_score += 0.1
        distance = hotel.get('distance_to_stadium', 5.0)
        distance_penalty = 1.0 / (1.0 + distance / 10.0)
        score += 0.1 * distance_penalty
        
        # Normalize score
        final_score = score / max_score if max_score > 0 else 0
        return final_score
    
    def recommend_hotels(self, request: RecommendationRequest) -> List[Dict]:
        """Simple recommendation logic without vector dimension issues"""
        
        print(f"\n{'='*50}")
        print(f"Simple Recommender - Getting recommendations:")
        print(f"  City: {request.city}")
        print(f"  Budget: {request.budget}")
        print(f"  Stars: {request.preferred_stars}")
        print(f"  Facilities: {[f.value for f in request.preferred_facilities]}")
        print(f"{'='*50}")
        
        # Prepare user preferences
        user_prefs = {
            'city': request.city,
            'budget': request.budget,
            'preferred_stars': request.preferred_stars,
            'preferred_facilities': [f.value for f in request.preferred_facilities]
        }
        
        # Filter hotels by city
        city_hotels = [h for h in self.hotels if h['city'] == request.city]
        
        print(f"Found {len(city_hotels)} hotels in {request.city}")
        
        if not city_hotels:
            return []
        
        # Calculate scores for each hotel
        recommendations = []
        for hotel in city_hotels:
            score = self.calculate_score(hotel, user_prefs)
            
            # Add some randomness for demo (remove in production)
            score = min(0.95, score + np.random.uniform(-0.05, 0.05))
            score = max(0.0, score)  # Ensure non-negative
            
            recommendations.append({
                **hotel,
                'similarity_score': score
            })
        
        # Sort by score
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Get top 5
        top_recommendations = recommendations[:5]
        
        print(f"\nTop recommendations:")
        for i, rec in enumerate(top_recommendations, 1):
            print(f"{i}. {rec['hotel_name']}: {rec['similarity_score']:.3f}")
        
        # Generate explanations
        final_recommendations = []
        for rec in top_recommendations:
            try:
                explanation = self.gpt_explainer.generate_explanation(
                    rec,
                    {
                        'city': request.city,
                        'budget': request.budget,
                        'preferred_stars': request.preferred_stars,
                        'preferred_facilities': user_prefs['preferred_facilities']
                    },
                    rec['similarity_score']
                )
            except Exception as e:
                print(f"GPT explanation failed: {e}")
                # Fallback explanation
                match_percent = rec['similarity_score'] * 100
                facilities_str = ', '.join(rec['facilities'][:3]) if rec['facilities'] else 'basic amenities'
                explanation = (
                    f"This {rec['star_rating']} hotel in {rec['city']} is a great match "
                    f"with a {match_percent:.0f}% score. It offers {len(rec['facilities'])} "
                    f"amenities including {facilities_str} and is "
                    f"{rec['distance_to_stadium']}km from the stadium."
                )
            
            final_recommendations.append({
                **rec,
                'explanation': explanation
            })
        
        return final_recommendations