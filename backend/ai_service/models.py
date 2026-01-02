from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class BudgetLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class StarRating(str, Enum):
    THREE_STAR = "ThreeStar"
    FOUR_STAR = "FourStar"
    FIVE_STAR = "FiveStar"

class MoroccanCity(str, Enum):
    CASABLANCA = "Casablanca"
    RABAT = "Rabat"
    MARRAKECH = "Marrakech"
    AGADIR = "Agadir"
    TANGIER = "Tangier"
    FES = "Fes"

class HotelFacility(str, Enum):
    # IMPORTANT: This must match the all_facilities list in recommender.py
    WIFI = "WiFi"
    POOL = "Pool"
    GYM = "Gym"
    RESTAURANT = "Restaurant"
    PARKING = "Parking"
    SPA = "Spa"
    AIRPORT_SHUTTLE = "AirportShuttle"
    BUSINESS_CENTER = "BusinessCenter"
    BAR = "Bar"
    ROOM_SERVICE = "RoomService"

class RecommendationRequest(BaseModel):
    city: MoroccanCity
    budget: BudgetLevel
    preferred_stars: StarRating
    preferred_facilities: List[HotelFacility]

class HotelRecommendation(BaseModel):
    hotel_id: int
    hotel_name: str
    city: str
    country: str
    star_rating: str
    facilities: List[str]
    distance_to_stadium: float
    similarity_score: float
    price_category: str
    explanation: str

class RecommendationResponse(BaseModel):
    recommendations: List[HotelRecommendation]
    user_profile: dict