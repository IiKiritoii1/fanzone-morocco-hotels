import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any
from .models import RecommendationRequest, HotelFacility, BudgetLevel, StarRating
from .gpt_explainer import GPTExplainer

class HotelRecommender:
    def __init__(self):
        self.gpt_explainer = GPTExplainer()
        
        # IMPORTANT: Define ALL facilities in one place
        # This should match the HotelFacility enum in models.py
        self.all_facilities = [
            'WiFi', 'Pool', 'Gym', 'Restaurant', 'Parking', 
            'Spa', 'AirportShuttle', 'BusinessCenter', 'Bar', 'RoomService'
        ]
        
        # Price mapping
        self.budget_mapping = {
            BudgetLevel.LOW: ['Economy'],
            BudgetLevel.MEDIUM: ['Standard', 'Premium'],
            BudgetLevel.HIGH: ['Luxury', 'Premium']
        }
        
        # Star rating weight mapping
        self.star_weights = {
            StarRating.THREE_STAR: 0.8,
            StarRating.FOUR_STAR: 1.0,
            StarRating.FIVE_STAR: 1.2
        }
        
        # Budget categories (must match what's used in hotel vectors)
        self.budget_categories = ['Economy', 'Standard', 'Premium', 'Luxury']
        
        self.hotels = self._create_sample_data()
        print(f"✓ Loaded {len(self.hotels)} sample hotels")
        print(f"✓ Available facilities: {self.all_facilities}")
    
    def _create_sample_data(self):
        """Create sample hotel data"""
        sample_hotels = []
        
        hotels_by_city = {
            'Casablanca': [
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
                }
            ],
            'Marrakech': [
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
                }
            ],
            'Rabat': [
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
                }
            ],
            'Agadir': [
                {
                    'hotel_id': 8,
                    'hotel_name': 'Agadir Beach Resort',
                    'city': 'Agadir',
                    'country': 'Morocco',
                    'star_rating': 'FourStar',
                    'price_category': 'Premium',
                    'facilities': ['WiFi', 'Pool', 'Gym', 'Restaurant'],
                    'distance_to_stadium': 3.2
                }
            ],
            'Tangier': [
                {
                    'hotel_id': 9,
                    'hotel_name': 'Tangier City Hotel',
                    'city': 'Tangier',
                    'country': 'Morocco',
                    'star_rating': 'FourStar',
                    'price_category': 'Standard',
                    'facilities': ['WiFi', 'Restaurant', 'Parking'],
                    'distance_to_stadium': 2.3
                }
            ],
            'Fes': [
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
        }
        
        # Flatten the list
        for city_hotels in hotels_by_city.values():
            sample_hotels.extend(city_hotels)
            
        return sample_hotels
    
    def create_user_profile(self, request: RecommendationRequest) -> Dict[str, Any]:
        """Create vector representation of user preferences"""
        
        # Create facilities vector - CRITICAL: Use self.all_facilities in order
        facilities_vector = [
            1 if facility in [f.value for f in request.preferred_facilities] else 0 
            for facility in self.all_facilities
        ]
        
        print(f"User preferred facilities: {[f.value for f in request.preferred_facilities]}")
        print(f"User facilities vector ({len(facilities_vector)}): {facilities_vector}")
        
        # Star rating preference
        star_preference = request.preferred_stars
        
        # Budget preference
        budget_vector = self.budget_mapping.get(request.budget, ['Standard'])
        
        return {
            'facilities': facilities_vector,
            'star_preference': star_preference,
            'budget_preference': budget_vector,
            'city': request.city,
            'preferred_facilities_list': [f.value for f in request.preferred_facilities]
        }
    
    def create_hotel_vector(self, hotel: Dict) -> np.ndarray:
        """Create vector representation for a hotel"""
        
        # Create facilities vector - CRITICAL: Use self.all_facilities in the SAME order
        facilities_vec = np.array([
            1 if facility in hotel.get('facilities', []) else 0 
            for facility in self.all_facilities
        ])
        
        print(f"Hotel '{hotel['hotel_name']}' facilities: {hotel.get('facilities', [])}")
        print(f"Hotel facilities vector ({len(facilities_vec)}): {facilities_vec}")
        
        # Star rating weight
        star_weight = self.star_weights.get(hotel.get('star_rating'), 1.0)
        
        # Budget compatibility vector
        budget_vec = np.array([
            1 if hotel.get('price_category') == category else 0 
            for category in self.budget_categories
        ])
        
        # Combine features
        hotel_vector = np.concatenate([
            facilities_vec * star_weight,
            budget_vec * 0.5,
            np.array([star_weight])
        ])
        
        print(f"Hotel vector total length: {len(hotel_vector)}")
        return hotel_vector
    
    def calculate_similarity(self, user_vector: np.ndarray, hotel_vector: np.ndarray) -> float:
        """Calculate cosine similarity between user and hotel vectors"""
        try:
            # Reshape to 2D arrays for sklearn
            user_2d = user_vector.reshape(1, -1)
            hotel_2d = hotel_vector.reshape(1, -1)
            
            print(f"User vector shape: {user_2d.shape}")
            print(f"Hotel vector shape: {hotel_2d.shape}")
            
            if user_2d.shape[1] != hotel_2d.shape[1]:
                print(f"ERROR: Dimension mismatch! User: {user_2d.shape[1]}, Hotel: {hotel_2d.shape[1]}")
                # If mismatch, pad the smaller vector with zeros
                max_dim = max(user_2d.shape[1], hotel_2d.shape[1])
                if user_2d.shape[1] < max_dim:
                    user_2d = np.pad(user_2d, ((0, 0), (0, max_dim - user_2d.shape[1])))
                elif hotel_2d.shape[1] < max_dim:
                    hotel_2d = np.pad(hotel_2d, ((0, 0), (0, max_dim - hotel_2d.shape[1])))
                print(f"Fixed shapes - User: {user_2d.shape}, Hotel: {hotel_2d.shape}")
            
            similarity = cosine_similarity(user_2d, hotel_2d)[0][0]
            return float(similarity)
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    def filter_hotels_by_city(self, city: str) -> List[Dict]:
        """Filter hotels by city"""
        return [hotel for hotel in self.hotels if hotel['city'] == city]
    
    def recommend_hotels(self, request: RecommendationRequest) -> List[Dict]:
        """Main recommendation logic"""
        
        print(f"\n{'='*50}")
        print(f"Getting recommendations for:")
        print(f"  City: {request.city}")
        print(f"  Budget: {request.budget}")
        print(f"  Stars: {request.preferred_stars}")
        print(f"  Facilities: {[f.value for f in request.preferred_facilities]}")
        print(f"{'='*50}")
        
        # Create user profile
        user_profile = self.create_user_profile(request)
        
        # Create user vector
        user_facilities_vector = np.array(user_profile['facilities'])
        user_budget_vector = np.array([
            1 if cat in user_profile['budget_preference'] else 0 
            for cat in self.budget_categories
        ])
        user_star_weight = self.star_weights.get(request.preferred_stars, 1.0)
        
        # Build user vector (SAME structure as hotel vector)
        user_vector = np.concatenate([
            user_facilities_vector * user_star_weight,
            user_budget_vector * 0.5,
            np.array([user_star_weight])
        ])
        
        print(f"\nUser vector created. Total length: {len(user_vector)}")
        print(f"Facilities part: {len(user_facilities_vector)}")
        print(f"Budget part: {len(user_budget_vector)}")
        print(f"Star weight: 1")
        
        # Filter hotels by city first
        city_hotels = self.filter_hotels_by_city(request.city)
        
        print(f"\nFound {len(city_hotels)} hotels in {request.city}")
        
        if not city_hotels:
            print("No hotels found in this city")
            return []
        
        # Calculate similarity for each hotel
        recommendations = []
        
        for hotel in city_hotels:
            print(f"\n--- Processing: {hotel['hotel_name']} ---")
            
            # Create hotel vector
            hotel_vector = self.create_hotel_vector(hotel)
            
            # Calculate similarity
            similarity_score = self.calculate_similarity(user_vector, hotel_vector)
            
            # Apply distance penalty (closer is better)
            distance = hotel.get('distance_to_stadium', 5.0)
            distance_penalty = 1.0 / (1.0 + distance / 10.0)
            final_score = similarity_score * distance_penalty
            
            print(f"  Similarity: {similarity_score:.3f}")
            print(f"  Distance: {distance}km (penalty: {distance_penalty:.3f})")
            print(f"  Final score: {final_score:.3f}")
            
            # Add to recommendations
            recommendations.append({
                **hotel,
                'similarity_score': final_score
            })
        
        # Sort by similarity score (descending)
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Get top 5 recommendations
        top_recommendations = recommendations[:5]
        
        print(f"\n{'='*50}")
        print(f"Top {len(top_recommendations)} recommendations:")
        for i, rec in enumerate(top_recommendations, 1):
            print(f"{i}. {rec['hotel_name']}: {rec['similarity_score']:.3f}")
        print(f"{'='*50}")
        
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
                        'preferred_facilities': user_profile['preferred_facilities_list']
                    },
                    rec['similarity_score']
                )
            except Exception as e:
                print(f"GPT explanation failed: {e}")
                # Fallback explanation
                facilities_str = ', '.join(rec['facilities'][:3]) if rec['facilities'] else 'basic amenities'
                explanation = (
                    f"This {rec['star_rating']} hotel in {rec['city']} matches "
                    f"{(rec['similarity_score'] * 100):.0f}% of your preferences. "
                    f"It offers {len(rec['facilities'])} amenities including {facilities_str} "
                    f"and is located {rec['distance_to_stadium']}km from the stadium."
                )
            
            final_recommendations.append({
                **rec,
                'explanation': explanation
            })
        
        return final_recommendations