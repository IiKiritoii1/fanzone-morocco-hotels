import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

class Config:
    """Application configuration"""
    
    # Database
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_NAME = os.getenv("DB_NAME", "fanzone_hotels")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
    
    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Application
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # CORS
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    
    # Recommendation weights
    WEIGHTS = {
        "facilities": 0.4,
        "budget": 0.3,
        "star_rating": 0.2,
        "distance": 0.1
    }
    
    # Moroccan cities with stadium coordinates
    CITIES = {
        "Casablanca": {
            "stadium": "Stade Mohammed V",
            "coordinates": (33.5731, -7.5898),
            "teams": ["Raja CA", "Wydad AC"]
        },
        "Rabat": {
            "stadium": "Stade Moulay Abdallah",
            "coordinates": (33.9692, -6.8603),
            "teams": ["FAR Rabat", "FUS Rabat"]
        },
        "Marrakech": {
            "stadium": "Stade de Marrakech",
            "coordinates": (31.7099, -7.9835),
            "teams": ["Kawkab Marrakech"]
        },
        "Agadir": {
            "stadium": "Stade Adrar",
            "coordinates": (30.4189, -9.5766),
            "teams": ["Hassania Agadir"]
        },
        "Tangier": {
            "stadium": "Stade Ibn Batouta",
            "coordinates": (35.7595, -5.8340),
            "teams": ["Ittihad Tanger"]
        },
        "Fes": {
            "stadium": "Stade de Fès",
            "coordinates": (34.0331, -5.0003),
            "teams": ["MAS Fez", "Wydad Fez"]
        }
    }
    
    # Available facilities
    FACILITIES = [
        "WiFi", "Pool", "Gym", "Restaurant", "Parking",
        "Spa", "AirportShuttle", "BusinessCenter", "Bar", "RoomService",
        "AirConditioning", "FamilyRooms", "PetFriendly", "BeachAccess",
        "ConferenceRooms", "LaundryService", "MiniBar", "Safe"
    ]
    
    @classmethod
    def get_database_url(cls) -> str:
        """Get database connection URL"""
        return f"mysql+mysqlconnector://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate configuration"""
        required_fields = ["OPENAI_API_KEY"]
        missing = [field for field in required_fields if not getattr(cls, field)]
        
        if missing:
            print(f"Warning: Missing configuration fields: {missing}")
            return False
        return True


config = Config()