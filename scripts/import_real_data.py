#!/usr/bin/env python3
"""
Real TBO Data Import Script for FanZone Morocco
This script imports real hotel data from various formats
"""

import pandas as pd
import mysql.connector
import json
import os
import sys
from pathlib import Path
from datetime import datetime
import logging
from typing import Dict, List, Optional, Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('import_log.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TBODataImporter:
    """Import real TBO hotel data into the database"""
    
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.connection = None
        self.cursor = None
        
        # Moroccan cities to filter for
        self.moroccan_cities = {
            'Casablanca', 'Rabat', 'Marrakech', 'Marrakesh',
            'Agadir', 'Tangier', 'Tanger', 'Fes', 'Fez'
        }
        
        # City name standardization
        self.city_mapping = {
            'Marrakesh': 'Marrakech',
            'Tanger': 'Tangier',
            'Fez': 'Fes'
        }
        
        # Facility mapping from various formats
        self.facility_mapping = {
            # WiFi variations
            'Free WiFi': 'WiFi',
            'WiFi': 'WiFi',
            'Wireless Internet': 'WiFi',
            'Internet': 'WiFi',
            'Free Internet': 'WiFi',
            
            # Pool variations
            'Swimming Pool': 'Pool',
            'Outdoor Pool': 'Pool',
            'Indoor Pool': 'Pool',
            'Pool': 'Pool',
            'Swimming pool': 'Pool',
            
            # Gym variations
            'Fitness Center': 'Gym',
            'Gym': 'Gym',
            'Fitness Centre': 'Gym',
            'Fitness Room': 'Gym',
            'Exercise Room': 'Gym',
            
            # Restaurant variations
            'Restaurant': 'Restaurant',
            'On-site Restaurant': 'Restaurant',
            'Dining': 'Restaurant',
            'Breakfast Available': 'Restaurant',
            
            # Parking variations
            'Free Parking': 'Parking',
            'Parking': 'Parking',
            'Valet Parking': 'Parking',
            'Car Park': 'Parking',
            
            # Other facilities
            'Spa': 'Spa',
            'Wellness Center': 'Spa',
            'Airport Shuttle': 'AirportShuttle',
            'Shuttle Service': 'AirportShuttle',
            'Business Center': 'BusinessCenter',
            'Bar': 'Bar',
            'Lounge': 'Bar',
            'Room Service': 'RoomService',
            '24-hour Room Service': 'RoomService',
            'Air Conditioning': 'AirConditioning',
            'Family Rooms': 'FamilyRooms',
            'Pet Friendly': 'PetFriendly',
            'Beach Access': 'BeachAccess',
            'Conference Rooms': 'ConferenceRooms',
            'Meeting Rooms': 'ConferenceRooms',
            'Laundry Service': 'LaundryService',
            'Dry Cleaning': 'LaundryService',
            'Mini Bar': 'MiniBar',
            'Safe': 'Safe',
            'Safe Deposit Box': 'Safe'
        }
    
    def connect(self) -> bool:
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**self.db_config)
            self.cursor = self.connection.cursor(dictionary=True)
            logger.info("Connected to MySQL database")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from database"""
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Database connection closed")
    
    def load_data_file(self, file_path: str) -> Optional[pd.DataFrame]:
        """Load data from various file formats"""
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.csv':
                df = pd.read_csv(file_path, encoding='utf-8')
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif file_ext == '.json':
                df = pd.read_json(file_path)
            elif file_ext == '.parquet':
                df = pd.read_parquet(file_path)
            else:
                logger.error(f"Unsupported file format: {file_ext}")
                return None
            
            logger.info(f"Loaded {len(df)} records from {file_path}")
            return df
            
        except Exception as e:
            logger.error(f"Error loading file {file_path}: {e}")
            return None
    
    def detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """Detect column names in the dataset"""
        column_mapping = {}
        
        # Common column name variations
        column_patterns = {
            'hotel_name': ['hotel_name', 'hotelname', 'name', 'property_name', 'hotel'],
            'hotel_code': ['hotel_code', 'code', 'property_code', 'id'],
            'city': ['city', 'location_city', 'city_name', 'location'],
            'country': ['country', 'country_name', 'location_country'],
            'star_rating': ['star_rating', 'stars', 'category', 'rating', 'star_category'],
            'price': ['price', 'average_price', 'rate', 'nightly_rate'],
            'facilities': ['facilities', 'amenities', 'features', 'services', 'amenity'],
            'latitude': ['latitude', 'lat'],
            'longitude': ['longitude', 'lon', 'lng'],
            'address': ['address', 'location_address'],
            'description': ['description', 'overview', 'details']
        }
        
        df_columns = [col.lower() for col in df.columns]
        
        for standard_name, variations in column_patterns.items():
            for variation in variations:
                if variation in df_columns:
                    # Find the actual column name (preserving case)
                    actual_col = [col for col in df.columns if col.lower() == variation][0]
                    column_mapping[standard_name] = actual_col
                    break
        
        logger.info(f"Detected columns: {column_mapping}")
        return column_mapping
    
    def filter_moroccan_hotels(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
        """Filter hotels located in Moroccan cities"""
        if 'city' not in column_mapping:
            logger.warning("City column not found in dataset")
            return pd.DataFrame()
        
        city_col = column_mapping['city']
        
        # Create a case-insensitive city list
        moroccan_cities_lower = {city.lower() for city in self.moroccan_cities}
        
        # Filter Moroccan hotels
        mask = df[city_col].astype(str).str.lower().isin(moroccan_cities_lower)
        moroccan_df = df[mask].copy()
        
        if len(moroccan_df) == 0:
            logger.warning("No Moroccan hotels found in the dataset")
            return moroccan_df
        
        # Standardize city names
        moroccan_df[city_col] = moroccan_df[city_col].astype(str).str.title()
        for old_name, new_name in self.city_mapping.items():
            moroccan_df[city_col] = moroccan_df[city_col].replace(old_name, new_name)
        
        logger.info(f"Found {len(moroccan_df)} hotels in Moroccan cities")
        return moroccan_df
    
    def extract_facilities(self, facility_str: str) -> List[str]:
        """Extract facilities from string"""
        if pd.isna(facility_str):
            return []
        
        facilities = []
        facility_str_lower = str(facility_str).lower()
        
        # Try different parsing methods
        for std_facility, variations in self.get_facility_variations().items():
            for variation in variations:
                if variation.lower() in facility_str_lower:
                    if std_facility not in facilities:
                        facilities.append(std_facility)
                    break
        
        return facilities
    
    def get_facility_variations(self) -> Dict[str, List[str]]:
        """Get all variations for each standard facility"""
        variations = {}
        for key, value in self.facility_mapping.items():
            if value not in variations:
                variations[value] = []
            variations[value].append(key)
        return variations
    
    def calculate_stadium_distance(self, city: str, lat: float, lon: float) -> float:
        """Calculate distance to stadium (simulated for now)"""
        # In production, use actual stadium coordinates
        stadium_coords = {
            'Casablanca': (33.5731, -7.5898),
            'Rabat': (33.9692, -6.8603),
            'Marrakech': (31.7099, -7.9835),
            'Agadir': (30.4189, -9.5766),
            'Tangier': (35.7595, -5.8340),
            'Fes': (34.0331, -5.0003)
        }
        
        if city in stadium_coords and pd.notna(lat) and pd.notna(lon):
            # Simple Euclidean distance for simulation
            stadium_lat, stadium_lon = stadium_coords[city]
            distance = ((lat - stadium_lat)**2 + (lon - stadium_lon)**2)**0.5 * 111  # Convert to km
            return round(distance, 2)
        
        return round(5.0 + (hash(city) % 10) / 2, 2)  # Random distance between 5-10km
    
    def determine_price_category(self, star_rating: str, facilities_count: int) -> str:
        """Determine price category based on star rating and facilities"""
        if '5' in str(star_rating) or 'Five' in str(star_rating) or 'Luxury' in str(star_rating):
            return 'Luxury'
        elif '4' in str(star_rating) or 'Four' in str(star_rating) or 'Premium' in str(star_rating):
            return 'Premium'
        elif facilities_count > 7:
            return 'Standard'
        else:
            return 'Economy'
    
    def import_hotels(self, df: pd.DataFrame, column_mapping: Dict[str, str]):
        """Import hotels into database"""
        try:
            imported_count = 0
            skipped_count = 0
            
            for idx, row in df.iterrows():
                try:
                    # Extract basic information
                    hotel_name = row.get(column_mapping.get('hotel_name', ''), f'Hotel {idx}')
                    hotel_code = row.get(column_mapping.get('hotel_code', ''), f'TBO_{idx}')
                    city = row.get(column_mapping.get('city', ''), 'Unknown')
                    
                    # Skip if essential info missing
                    if pd.isna(hotel_name) or pd.isna(city) or city == 'Unknown':
                        skipped_count += 1
                        continue
                    
                    # Extract star rating
                    star_rating_raw = row.get(column_mapping.get('star_rating', 'ThreeStar'), 'ThreeStar')
                    star_rating = self.standardize_star_rating(star_rating_raw)
                    
                    # Extract facilities
                    facility_str = row.get(column_mapping.get('facilities', ''), '')
                    facilities = self.extract_facilities(facility_str)
                    
                    # Calculate distance to stadium
                    lat = row.get(column_mapping.get('latitude', None))
                    lon = row.get(column_mapping.get('longitude', None))
                    distance = self.calculate_stadium_distance(city, lat, lon)
                    
                    # Determine price category
                    price_category = self.determine_price_category(star_rating, len(facilities))
                    
                    # Insert hotel
                    hotel_query = """
                    INSERT INTO hotels (
                        hotel_code, hotel_name, city, country, star_rating,
                        price_category, distance_to_stadium, latitude, longitude,
                        average_price, description, created_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        hotel_name = VALUES(hotel_name),
                        star_rating = VALUES(star_rating),
                        price_category = VALUES(price_category),
                        distance_to_stadium = VALUES(distance_to_stadium),
                        updated_at = CURRENT_TIMESTAMP
                    """
                    
                    # Get price if available
                    price = row.get(column_mapping.get('price', None))
                    if pd.isna(price):
                        price = None
                    
                    # Get description
                    description = row.get(column_mapping.get('description', ''), '')
                    
                    hotel_values = (
                        str(hotel_code)[:50],
                        str(hotel_name)[:255],
                        str(city)[:100],
                        'Morocco',
                        star_rating,
                        price_category,
                        distance,
                        lat if pd.notna(lat) else None,
                        lon if pd.notna(lon) else None,
                        price,
                        str(description)[:1000],
                        datetime.now()
                    )
                    
                    self.cursor.execute(hotel_query, hotel_values)
                    hotel_id = self.cursor.lastrowid
                    
                    # Insert facilities
                    if facilities and hotel_id:
                        self.insert_hotel_facilities(hotel_id, facilities)
                    
                    imported_count += 1
                    
                    if imported_count % 10 == 0:
                        logger.info(f"Imported {imported_count} hotels...")
                        
                except Exception as e:
                    logger.error(f"Error importing hotel at index {idx}: {e}")
                    skipped_count += 1
                    continue
            
            self.connection.commit()
            logger.info(f"Import completed: {imported_count} hotels imported, {skipped_count} skipped")
            
            return imported_count
            
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error during import: {e}")
            raise
    
    def standardize_star_rating(self, rating) -> str:
        """Standardize star rating to our format"""
        rating_str = str(rating).lower()
        
        if '5' in rating_str or 'five' in rating_str or 'luxury' in rating_str:
            return 'FiveStar'
        elif '4' in rating_str or 'four' in rating_str or 'premium' in rating_str:
            return 'FourStar'
        elif '3' in rating_str or 'three' in rating_str or 'standard' in rating_str:
            return 'ThreeStar'
        else:
            # Try to extract number
            import re
            numbers = re.findall(r'\d+', rating_str)
            if numbers:
                num = int(numbers[0])
                if num >= 5:
                    return 'FiveStar'
                elif num >= 4:
                    return 'FourStar'
                else:
                    return 'ThreeStar'
            return 'ThreeStar'
    
    def insert_hotel_facilities(self, hotel_id: int, facilities: List[str]):
        """Insert hotel facilities into database"""
        try:
            # Get facility IDs
            facility_query = "SELECT facility_id, facility_name FROM facilities"
            self.cursor.execute(facility_query)
            facility_map = {row['facility_name']: row['facility_id'] for row in self.cursor.fetchall()}
            
            for facility in facilities:
                if facility in facility_map:
                    insert_query = """
                    INSERT IGNORE INTO hotel_facilities (hotel_id, facility_id)
                    VALUES (%s, %s)
                    """
                    self.cursor.execute(insert_query, (hotel_id, facility_map[facility]))
                    
        except Exception as e:
            logger.error(f"Error inserting facilities for hotel {hotel_id}: {e}")
    
    def run_import(self, file_path: str):
        """Main import pipeline"""
        logger.info(f"Starting import from: {file_path}")
        
        if not self.connect():
            return False
        
        try:
            # Load data
            df = self.load_data_file(file_path)
            if df is None or df.empty:
                logger.error("No data loaded")
                return False
            
            # Detect columns
            column_mapping = self.detect_columns(df)
            
            # Filter Moroccan hotels
            moroccan_df = self.filter_moroccan_hotels(df, column_mapping)
            if moroccan_df.empty:
                logger.error("No Moroccan hotels found")
                return False
            
            # Import hotels
            imported_count = self.import_hotels(moroccan_df, column_mapping)
            
            logger.info(f"Successfully imported {imported_count} hotels")
            return True
            
        except Exception as e:
            logger.error(f"Import failed: {e}")
            return False
        finally:
            self.disconnect()


def main():
    """Main function"""
    print("=" * 60)
    print("FanZone Morocco - Real TBO Data Importer")
    print("=" * 60)
    print()
    
    # Database configuration
    db_config = {
        'host': 'localhost',
        'port': 3306,
        'database': 'fanzone_hotels',
        'user': 'root',
        'password': 'password',
        'charset': 'utf8mb4'
    }
    
    # Ask for file path
    file_path = input("Enter path to TBO dataset file (CSV/Excel/JSON): ").strip()
    
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return
    
    # Create importer and run
    importer = TBODataImporter(db_config)
    
    print()
    print("Starting import process...")
    print("-" * 60)
    
    success = importer.run_import(file_path)
    
    print()
    print("=" * 60)
    if success:
        print("✅ IMPORT COMPLETED SUCCESSFULLY!")
    else:
        print("❌ IMPORT FAILED - Check logs for details")
    print("=" * 60)


if __name__ == "__main__":
    main()