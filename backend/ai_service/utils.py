import json
import logging
from typing import Any, Dict, List
from datetime import datetime
import numpy as np

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def setup_logging():
    """Setup application logging"""
    return logger

def validate_request_data(data: Dict[str, Any]) -> List[str]:
    """Validate recommendation request data"""
    errors = []
    
    required_fields = ['city', 'budget', 'preferred_stars', 'preferred_facilities']
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    
    if 'city' in data and data['city'] not in ['Casablanca', 'Rabat', 'Marrakech', 'Agadir', 'Tangier', 'Fes']:
        errors.append(f"Invalid city: {data['city']}. Must be one of: Casablanca, Rabat, Marrakech, Agadir, Tangier, Fes")
    
    if 'budget' in data and data['budget'] not in ['low', 'medium', 'high']:
        errors.append("Invalid budget. Must be: low, medium, or high")
    
    if 'preferred_stars' in data and data['preferred_stars'] not in ['ThreeStar', 'FourStar', 'FiveStar']:
        errors.append("Invalid star rating. Must be: ThreeStar, FourStar, or FiveStar")
    
    return errors

def calculate_distance_penalty(distance_km: float) -> float:
    """Calculate penalty based on distance to stadium"""
    if distance_km <= 1:
        return 1.0  # No penalty for very close
    elif distance_km <= 5:
        return 0.9  # Small penalty
    elif distance_km <= 10:
        return 0.7  # Medium penalty
    else:
        return 0.5  # High penalty for far away

def normalize_scores(scores: List[float]) -> List[float]:
    """Normalize scores to range [0, 1]"""
    if not scores:
        return scores
    
    min_score = min(scores)
    max_score = max(scores)
    
    if max_score == min_score:
        return [1.0] * len(scores)
    
    return [(score - min_score) / (max_score - min_score) for score in scores]

def format_facilities(facilities: List[str]) -> str:
    """Format facilities list for display"""
    if not facilities:
        return "No facilities listed"
    
    # Group by category
    basic = ['WiFi', 'Parking', 'AirConditioning']
    leisure = ['Pool', 'Gym', 'Spa', 'BeachAccess']
    services = ['Restaurant', 'Bar', 'RoomService', 'LaundryService']
    business = ['BusinessCenter', 'ConferenceRooms']
    special = ['AirportShuttle', 'FamilyRooms', 'PetFriendly']
    
    grouped = {}
    for facility in facilities:
        if facility in basic:
            grouped.setdefault('Basic', []).append(facility)
        elif facility in leisure:
            grouped.setdefault('Leisure', []).append(facility)
        elif facility in services:
            grouped.setdefault('Services', []).append(facility)
        elif facility in business:
            grouped.setdefault('Business', []).append(facility)
        else:
            grouped.setdefault('Special', []).append(facility)
    
    formatted = []
    for category, items in grouped.items():
        formatted.append(f"{category}: {', '.join(items)}")
    
    return ' | '.join(formatted)

def save_recommendation_log(user_data: Dict[str, Any], recommendations: List[Dict[str, Any]]):
    """Log recommendation results for analysis"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'user_data': user_data,
        'recommendations': [
            {
                'hotel_id': rec.get('hotel_id'),
                'hotel_name': rec.get('hotel_name'),
                'score': rec.get('similarity_score'),
                'distance': rec.get('distance_to_stadium')
            }
            for rec in recommendations[:3]  # Log top 3
        ]
    }
    
    try:
        with open('logs/recommendations.jsonl', 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        logger.error(f"Failed to save recommendation log: {e}")

def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in kilometers"""
    from math import radians, sin, cos, sqrt, atan2
    
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert to radians
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)
    
    # Differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formula
    a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    
    return R * c