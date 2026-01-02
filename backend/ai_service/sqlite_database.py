import sqlite3
import json
from typing import List, Dict, Any
import os

class SQLiteDatabase:
    def __init__(self):
        self.db_path = "hotels.db"
        self.connection = None
        self.connect()
    
    def connect(self):
        """Connect to SQLite database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Return rows as dictionaries
            self.create_tables()
            print(f"Connected to SQLite database: {self.db_path}")
            return True
        except Exception as e:
            print(f"Error connecting to SQLite: {e}")
            return False
    
    def create_tables(self):
        """Create necessary tables"""
        cursor = self.connection.cursor()
        
        # Create hotels table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS hotels (
                hotel_id INTEGER PRIMARY KEY AUTOINCREMENT,
                hotel_name TEXT NOT NULL,
                city TEXT NOT NULL,
                country TEXT DEFAULT 'Morocco',
                star_rating TEXT,
                price_category TEXT,
                facilities TEXT,
                distance_to_stadium REAL DEFAULT 5.0
            )
        """)
        
        # Check if we have data
        cursor.execute("SELECT COUNT(*) FROM hotels")
        count = cursor.fetchone()[0]
        
        if count == 0:
            self.insert_sample_data()
        
        self.connection.commit()
        cursor.close()
    
    def insert_sample_data(self):
        """Insert sample hotel data"""
        sample_hotels = [
            ('Hotel Casablanca Royale', 'Casablanca', 'FourStar', 'Premium', 'WiFi,Pool,Gym,Restaurant,Parking', 2.5),
            ('Atlas Hotel & Spa', 'Casablanca', 'FiveStar', 'Luxury', 'WiFi,Pool,Gym,Spa,Restaurant,Bar,RoomService', 5.1),
            ('Morocco Palace Hotel', 'Casablanca', 'ThreeStar', 'Standard', 'WiFi,Parking,Restaurant', 1.8),
            ('Marrakech Oasis Resort', 'Marrakech', 'FourStar', 'Standard', 'WiFi,Pool,Restaurant,Parking', 3.8),
            ('Royal Mirage Hotel', 'Marrakech', 'FiveStar', 'Luxury', 'WiFi,Pool,Gym,Spa,Restaurant,Parking,Bar,RoomService', 2.2),
            ('Rabat Capital Hotel', 'Rabat', 'FourStar', 'Standard', 'WiFi,Restaurant,Parking', 1.5),
            ('Ocean View Resort', 'Rabat', 'FiveStar', 'Luxury', 'WiFi,Pool,Spa,Restaurant,Bar', 4.3),
            ('Agadir Beach Resort', 'Agadir', 'FourStar', 'Premium', 'WiFi,Pool,Gym,Restaurant,BeachAccess', 3.2),
            ('Tangier City Hotel', 'Tangier', 'FourStar', 'Standard', 'WiFi,Restaurant,Parking', 2.3),
            ('Fes Heritage Hotel', 'Fes', 'FourStar', 'Premium', 'WiFi,Pool,Restaurant,Spa', 2.9)
        ]
        
        cursor = self.connection.cursor()
        cursor.executemany("""
            INSERT INTO hotels (hotel_name, city, star_rating, price_category, facilities, distance_to_stadium)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_hotels)
        
        self.connection.commit()
        cursor.close()
        print(f"Inserted {len(sample_hotels)} sample hotels")
    
    def get_all_hotels(self) -> List[Dict[str, Any]]:
        """Get all hotels from database"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM hotels")
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            hotel = dict(row)
            # Convert facilities string to list
            if hotel['facilities']:
                hotel['facilities'] = [f.strip() for f in hotel['facilities'].split(',')]
            else:
                hotel['facilities'] = []
            results.append(hotel)
        
        cursor.close()
        return results
    
    def get_hotels_by_city(self, city: str) -> List[Dict[str, Any]]:
        """Get hotels by city"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM hotels WHERE city = ?", (city,))
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            hotel = dict(row)
            if hotel['facilities']:
                hotel['facilities'] = [f.strip() for f in hotel['facilities'].split(',')]
            else:
                hotel['facilities'] = []
            results.append(hotel)
        
        cursor.close()
        return results