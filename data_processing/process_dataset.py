#!/usr/bin/env python3
"""
TBO Hotels Dataset Processor for FanZone Morocco
Processes TBO Hotels dataset and imports into MySQL database
"""

import pandas as pd
import numpy as np
import json
import mysql.connector
from mysql.connector import Error
import os
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TBODatasetProcessor:
    """Process TBO Hotels dataset for Moroccan cities"""
    
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.connection = None
        self.moroccan_cities = [
            'Casablanca', 'Rabat', 'Marrakech', 'Marrakesh', 
            'Agadir', 'Tangier', 'Tanger', 'Fes', 'Fez'
        ]
        
        # Standardize city names
        self.city_mapping = {
            'Marrakesh': 'Marrakech',
            'Tanger': 'Tangier',
            'Fez': 'Fes'
        }
        
        # Facility mapping from TBO to our system
        self.facility_mapping = {
            'Free WiFi': 'WiFi',
            'WiFi': 'WiFi',
            'Swimming Pool': 'Pool',
            'Pool': 'Pool',
            'Fitness Center': 'Gym',
            'Gym': 'Gym',
            'Restaurant': 'Restaurant',
            'Free Parking': 'Parking',
            'Parking': 'Parking',
            'Spa': 'Spa',
            'Airport Shuttle': 'AirportShuttle',
            'Business Center': 'BusinessCenter',
            'Bar': 'Bar',
            'Room Service': 'RoomService',
            'Air Conditioning': 'AirConditioning',
            'Family Rooms': 'FamilyRooms',
            'Pet Friendly': 'PetFriendly',
            'Beach Access': 'BeachAccess',
            'Conference Rooms': 'ConferenceRooms',
            'Laundry Service': 'LaundryService',
            'Mini Bar': 'MiniBar',
            'Safe': 'Safe'
        }
    
    def connect_to_database(self) -> bool:
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(**self.db_config)
            if self.connection.is_connected():
                logger.info("Connected to MySQL database")
                return True
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
        return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Database connection closed")
    
    def load_tbo_dataset(self, file_path: str) -> pd.DataFrame:
        """Load TBO Hotels dataset"""
        try:
            # Check file extension
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path)
            elif file_path.endswith('.json'):
                df = pd.read_json(file_path)
            else:
                raise ValueError("Unsupported file format. Use CSV, Excel, or JSON")
            
            logger.info(f"Loaded dataset with {len(df)} rows and {len(df.columns)} columns")
            return df
        
        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
            raise
    
    def filter_moroccan_hotels(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter hotels in Moroccan cities"""
        # Check for city column variations
        city_columns = ['city', 'City', 'CITY', 'location_city', 'Location']
        
        city_col = None
        for col in city_columns:
            if col in df.columns:
                city_col = col
                break
        
        if not city_col:
            raise ValueError("No city column found in dataset")
        
        # Filter for Moroccan cities
        mask = df[city_col].astype(str).str.title().isin(self.moroccan_cities)
        moroccan_hotels = df[mask].copy()
        
        # Standardize city names
        moroccan_hotels[city_col] = moroccan_hotels[city_col].astype(str).str.title()
        moroccan_hotels[city_col] = moroccan_hotels[city_col].replace(self.city_mapping)
        
        logger.info(f"Found {len(moroccan_hotels)} hotels in Moroccan cities")
        return moroccan_hotels
    
    def extract_star_rating(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract and standardize star ratings"""
        # Check for rating columns
        rating_columns = ['star_rating', 'stars', 'StarRating', 'category', 'rating']
        
        rating_col = None
        for col in rating_columns:
            if col in df.columns:
                rating_col = col
                break
        
        if rating_col:
            # Convert to standardized star rating
            df['star_rating_standard'] = df[rating_col].apply(self._standardize_star_rating)
        else:
            # If no rating column, assign based on other features
            df['star_rating_standard'] = 'ThreeStar'
        
        return df
    
    def _standardize_star_rating(self, rating):
        """Standardize star ratings to our format"""
        if pd.isna(rating):
            return 'ThreeStar'
        
        rating_str = str(rating).lower()
        
        if '5' in rating_str or 'five' in rating_str or 'luxury' in rating_str:
            return 'FiveStar'
        elif '4' in rating_str or 'four' in rating_str or 'premium' in rating_str:
            return 'FourStar'
        elif '3' in rating_str or 'three' in rating_str or 'standard' in rating_str:
            return 'ThreeStar'
        else:
            # Try to extract numeric rating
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
    
    def extract_facilities(self, df: pd.DataFrame) -> Dict[int, List[str]]:
        """Extract facilities from hotel data"""
        facilities_by_hotel = {}
        
        # Check for facilities columns
        facility_columns = ['facilities', 'amenities', 'features', 'services']
        
        facility_col = None
        for col in facility_columns:
            if col in df.columns:
                facility_col = col
                break
        
        if not facility_col:
            logger.warning("No facilities column found in dataset")
            return facilities_by_hotel
        
        for idx, row in df.iterrows():
            hotel_facilities = []
            
            if pd.notna(row[facility_col]):
                # Try different formats
                facilities_str = str(row[facility_col])
                
                # If it's a list-like string
                if '[' in facilities_str and ']' in facilities_str:
                    try:
                        facilities_list = json.loads(facilities_str.replace("'", '"'))
                    except:
                        facilities_list = [f.strip() for f in facilities_str.strip('[]').split(',')]
                # If it's comma-separated
                elif ',' in facilities_str:
                    facilities_list = [f.strip() for f in facilities_str.split(',')]
                else:
                    facilities_list = [facilities_str]
                
                # Map to standardized facilities
                for facility in facilities_list:
                    for key, value in self.facility_mapping.items():
                        if key.lower() in facility.lower():
                            if value not in hotel_facilities:
                                hotel_facilities.append(value)
                            break
            
            facilities_by_hotel[idx] = hotel_facilities
        
        logger.info(f"Extracted facilities for {len(facilities_by_hotel)} hotels")
        return facilities_by_hotel
    
    def calculate_stadium_distances(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate distances to stadiums (simulated for now)"""
        # In real implementation, use actual coordinates
        # For now, simulate based on city
        
        stadium_distances = {
            'Casablanca': np.random.uniform(1, 10, len(df[df['city'] == 'Casablanca'])),
            'Rabat': np.random.uniform(1, 8, len(df[df['city'] == 'Rabat'])),
            'Marrakech': np.random.uniform(1, 12, len(df[df['city'] == 'Marrakech'])),
            'Agadir': np.random.uniform(1, 15, len(df[df['city'] == 'Agadir'])),
            'Tangier': np.random.uniform(1, 9, len(df[df['city'] == 'Tangier'])),
            'Fes': np.random.uniform(1, 11, len(df[df['city'] == 'Fes']))
        }
        
        distances = []
        for _, row in df.iterrows():
            city = row['city']
            if city in stadium_distances and len(stadium_distances[city]) > 0:
                distances.append(stadium_distances[city][0])
                stadium_distances[city] = stadium_distances[city][1:]
            else:
                distances.append(np.random.uniform(1, 15))
        
        df['distance_to_stadium'] = distances
        return df
    
    def assign_price_category(self, df: pd.DataFrame) -> pd.DataFrame:
        """Assign price category based on star rating and features"""
        price_categories = []
        
        for _, row in df.iterrows():
            star_rating = row.get('star_rating_standard', 'ThreeStar')
            
            if star_rating == 'FiveStar':
                price_categories.append('Luxury')
            elif star_rating == 'FourStar':
                price_categories.append('Premium')
            else:
                # Check if it has premium facilities
                facilities_count = len(row.get('facilities_list', []))
                if facilities_count > 5:
                    price_categories.append('Standard')
                else:
                    price_categories.append('Economy')
        
        df['price_category'] = price_categories
        return df
    
    def insert_hotels_to_database(self, df: pd.DataFrame, facilities_dict: Dict[int, List[str]]):
        """Insert processed hotels into database"""
        cursor = self.connection.cursor(dictionary=True)
        
        try:
            # Get existing facilities from database
            cursor.execute("SELECT facility_id, facility_name FROM facilities")
            existing_facilities = {row['facility_name']: row['facility_id'] for row in cursor.fetchall()}
            
            hotel_ids = {}
            
            for idx, row in df.iterrows():
                # Insert hotel
                hotel_query = """
                INSERT INTO hotels (
                    hotel_code, hotel_name, city, country, star_rating,
                    price_category, distance_to_stadium, description
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                
                hotel_values = (
                    f"TBO_{idx}",
                    row.get('hotel_name', f'Hotel {idx}'),
                    row['city'],
                    'Morocco',
                    row.get('star_rating_standard', 'ThreeStar'),
                    row.get('price_category', 'Standard'),
                    row.get('distance_to_stadium', 5.0),
                    row.get('description', '')
                )
                
                cursor.execute(hotel_query, hotel_values)
                hotel_id = cursor.lastrowid
                hotel_ids[idx] = hotel_id
                
                # Insert facilities
                if idx in facilities_dict:
                    for facility in facilities_dict[idx]:
                        if facility in existing_facilities:
                            facility_query = """
                            INSERT INTO hotel_facilities (hotel_id, facility_id)
                            VALUES (%s, %s)
                            ON DUPLICATE KEY UPDATE is_available = TRUE
                            """
                            cursor.execute(facility_query, (hotel_id, existing_facilities[facility]))
            
            self.connection.commit()
            logger.info(f"Inserted {len(hotel_ids)} hotels into database")
            
        except Error as e:
            self.connection.rollback()
            logger.error(f"Error inserting hotels: {e}")
            raise
        finally:
            cursor.close()
    
    def process_and_import(self, dataset_path: str):
        """Main processing pipeline"""
        logger.info(f"Starting processing of dataset: {dataset_path}")
        
        # Load dataset
        df = self.load_tbo_dataset(dataset_path)
        
        # Filter Moroccan hotels
        df_moroccan = self.filter_moroccan_hotels(df)
        
        if len(df_moroccan) == 0:
            logger.warning("No Moroccan hotels found in dataset")
            return
        
        # Process star ratings
        df_moroccan = self.extract_star_rating(df_moroccan)
        
        # Extract facilities
        facilities_dict = self.extract_facilities(df_moroccan)
        df_moroccan['facilities_list'] = df_moroccan.index.map(
            lambda x: facilities_dict.get(x, [])
        )
        
        # Calculate distances
        df_moroccan = self.calculate_stadium_distances(df_moroccan)
        
        # Assign price categories
        df_moroccan = self.assign_price_category(df_moroccan)
        
        # Connect to database
        if not self.connect_to_database():
            raise ConnectionError("Failed to connect to database")
        
        try:
            # Import to database
            self.insert_hotels_to_database(df_moroccan, facilities_dict)
            logger.info("Dataset import completed successfully")
            
        finally:
            self.disconnect()


def main():
    """Main function"""
    # Database configuration
    db_config = {
        'host': 'localhost',
        'database': 'fanzone_hotels',
        'user': 'root',
        'password': 'password',
        'port': 3306
    }
    
    # Path to TBO dataset
    dataset_path = input("Enter path to TBO Hotels dataset: ").strip()
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found: {dataset_path}")
        return
    
    # Create processor and run
    processor = TBODatasetProcessor(db_config)
    
    try:
        processor.process_and_import(dataset_path)
        print("✅ Dataset processing completed successfully!")
    except Exception as e:
        print(f"❌ Error processing dataset: {e}")
        logger.error(f"Processing failed: {e}")


if __name__ == "__main__":
    main()  