# FanZone Morocco Hotel Recommendation API Documentation

## Base URL http://localhost:8000

## Authentication
Currently, no authentication is required for development. In production, API keys will be implemented.

## Endpoints

### 1. Health Check
**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "hotel-recommendation",
  "timestamp": "2024-01-15T10:30:00Z"
}