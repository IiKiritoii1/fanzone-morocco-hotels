from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import uvicorn

from .models import RecommendationRequest, RecommendationResponse, HotelRecommendation
# Use the simple recommender instead
from .simple_recommender import SimpleHotelRecommender  # Changed from recommender

app = FastAPI(
    title="FanZone Morocco Hotel Recommendation API",
    description="AI-powered hotel recommendation system for football fans in Morocco",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize recommender
recommender = SimpleHotelRecommender()  # Use simple recommender

@app.get("/")
async def root():
    return {
        "message": "Welcome to FanZone Morocco Hotel Recommendation API",
        "endpoints": {
            "GET /": "This info page",
            "POST /api/recommend-hotels": "Get hotel recommendations",
            "GET /api/cities": "Get available cities",
            "GET /health": "Health check"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "hotel-recommendation"}

@app.get("/api/cities")
async def get_cities():
    """Get list of available Moroccan cities"""
    cities = ["Casablanca", "Rabat", "Marrakech", "Agadir", "Tangier", "Fes"]
    return {"cities": cities}

@app.post("/api/recommend-hotels", response_model=RecommendationResponse)
async def recommend_hotels(request: RecommendationRequest):
    """Get hotel recommendations based on user preferences"""
    try:
        print(f"\n📡 API Request received: {request.dict()}")
        
        recommendations = recommender.recommend_hotels(request)
        
        # Convert to response model
        hotel_recommendations = []
        for rec in recommendations:
            hotel_recommendations.append(
                HotelRecommendation(
                    hotel_id=rec['hotel_id'],
                    hotel_name=rec['hotel_name'],
                    city=rec['city'],
                    country=rec['country'],
                    star_rating=rec['star_rating'],
                    facilities=rec['facilities'],
                    distance_to_stadium=rec['distance_to_stadium'],
                    similarity_score=rec['similarity_score'],
                    price_category=rec['price_category'],
                    explanation=rec['explanation']
                )
            )
        
        response = RecommendationResponse(
            recommendations=hotel_recommendations,
            user_profile={
                "city": request.city,
                "budget": request.budget,
                "preferred_stars": request.preferred_stars,
                "preferred_facilities": [f.value for f in request.preferred_facilities]
            }
        )
        
        print(f"✅ API Response: {len(hotel_recommendations)} recommendations")
        return response
        
    except Exception as e:
        print(f"❌ API Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Recommendation error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)