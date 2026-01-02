import os
from dotenv import load_dotenv
import json

load_dotenv()

class GPTExplainer:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.model = "gpt-3.5-turbo"
        
        # Only import openai if we have an API key
        if self.api_key and self.api_key != "your_openai_api_key_here":
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                self.gpt_enabled = True
                print("✓ GPT explanations enabled")
            except ImportError:
                print("⚠ OpenAI package not installed, using fallback explanations")
                self.client = None
                self.gpt_enabled = False
        else:
            self.client = None
            self.gpt_enabled = False
            print("⚠ GPT explanations disabled (no API key). Using fallback explanations.")
    
    def generate_explanation(self, hotel, user_preferences, similarity_score):
        """Generate natural language explanation for hotel recommendation"""
        
        if not self.gpt_enabled:
            # Fallback explanation without GPT
            return self._generate_fallback_explanation(hotel, user_preferences, similarity_score)
        
        prompt = f"""
        You are explaining hotel recommendations for football fans visiting Morocco for CAN 2025 and World Cup 2030.
        
        User Preferences:
        - City: {user_preferences['city']}
        - Budget: {user_preferences['budget']}
        - Preferred Star Rating: {user_preferences['preferred_stars']}
        - Desired Facilities: {', '.join(user_preferences['preferred_facilities'])}
        
        Hotel Details:
        - Name: {hotel['hotel_name']}
        - Star Rating: {hotel['star_rating']}
        - City: {hotel['city']}
        - Facilities: {', '.join(hotel['facilities'])}
        - Distance to Stadium: {hotel['distance_to_stadium']} km
        - Price Category: {hotel['price_category']}
        - Match Score: {similarity_score:.2%}
        
        Generate a brief, friendly explanation (2-3 sentences) explaining why this hotel is a good match for the user's preferences.
        Focus on:
        1. How it matches their budget and star preferences
        2. Key facilities that align with their needs
        3. Proximity to the football stadium
        4. Why it's great for football fans
        
        Make it engaging and enthusiastic!
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful hotel recommendation expert for football fans in Morocco."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=150
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating GPT explanation: {e}")
            # Fallback to non-GPT explanation
            return self._generate_fallback_explanation(hotel, user_preferences, similarity_score)
    
    def _generate_fallback_explanation(self, hotel, user_preferences, similarity_score):
        """Generate explanation without GPT"""
        match_percentage = similarity_score * 100
        
        facilities_match = set(user_preferences['preferred_facilities']) & set(hotel['facilities'])
        
        explanation_parts = []
        
        # Budget match
        budget_map = {'low': 'Economy', 'medium': 'Standard/Premium', 'high': 'Luxury/Premium'}
        expected_budget = budget_map.get(user_preferences['budget'], 'Standard')
        
        if hotel['price_category'] in expected_budget or \
           (hotel['price_category'] == 'Premium' and 'Premium' in expected_budget):
            explanation_parts.append(f"Perfectly matches your {user_preferences['budget']} budget")
        
        # Star rating match
        if hotel['star_rating'] == user_preferences['preferred_stars']:
            explanation_parts.append(f"Exactly matches your preferred {hotel['star_rating']} rating")
        elif hotel['star_rating'] == 'FiveStar' and user_preferences['preferred_stars'] == 'FourStar':
            explanation_parts.append(f"Exceeds your expectations with a FiveStar rating")
        elif hotel['star_rating'] == 'FourStar' and user_preferences['preferred_stars'] == 'ThreeStar':
            explanation_parts.append(f"Upgrades your stay with a FourStar rating")
        
        # Facilities match
        if facilities_match:
            facilities_str = ', '.join(list(facilities_match)[:3])
            explanation_parts.append(f"Includes your desired facilities: {facilities_str}")
        elif hotel['facilities']:
            explanation_parts.append(f"Offers {len(hotel['facilities'])} amenities including {', '.join(hotel['facilities'][:3])}")
        
        # Distance
        if hotel['distance_to_stadium'] <= 3:
            explanation_parts.append(f"Very close to the stadium ({hotel['distance_to_stadium']}km)")
        elif hotel['distance_to_stadium'] <= 6:
            explanation_parts.append(f"Conveniently located near the stadium ({hotel['distance_to_stadium']}km)")
        
        # Combine parts
        if explanation_parts:
            explanation = f"This hotel matches {match_percentage:.0f}% of your preferences. "
            explanation += ' '.join(explanation_parts) + '.'
            explanation += " Great choice for football fans!"
        else:
            explanation = f"This {hotel['star_rating']} hotel offers good value with {len(hotel['facilities'])} amenities and is {hotel['distance_to_stadium']}km from the stadium."
        
        return explanation