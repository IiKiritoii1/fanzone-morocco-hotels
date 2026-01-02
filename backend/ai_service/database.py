import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.database = os.getenv("DB_NAME", "fanzone_hotels")
        self.user = os.getenv("DB_USER", "root")
        self.password = os.getenv("DB_PASSWORD", "password")
        self.connection = None
        
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            if self.connection.is_connected():
                print("Connected to MySQL database")
                return True
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
        return False
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")
    
    def get_hotels_by_city(self, city):
        query = """
        SELECT 
            h.hotel_id,
            h.hotel_name,
            h.city,
            h.country,
            h.star_rating,
            h.price_category,
            GROUP_CONCAT(DISTINCT f.facility_name) as facilities,
            h.distance_to_stadium
        FROM hotels h
        LEFT JOIN hotel_facilities hf ON h.hotel_id = hf.hotel_id
        LEFT JOIN facilities f ON hf.facility_id = f.facility_id
        WHERE h.city = %s
        GROUP BY h.hotel_id, h.hotel_name, h.city, h.country, h.star_rating, 
                 h.price_category, h.distance_to_stadium
        """
        
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute(query, (city,))
        results = cursor.fetchall()
        
        # Convert facilities string to list
        for row in results:
            if row['facilities']:
                row['facilities'] = row['facilities'].split(',')
            else:
                row['facilities'] = []
        
        cursor.close()
        return results
    
    def get_all_hotels(self):
        query = """
        SELECT 
            h.hotel_id,
            h.hotel_name,
            h.city,
            h.country,
            h.star_rating,
            h.price_category,
            GROUP_CONCAT(DISTINCT f.facility_name) as facilities,
            h.distance_to_stadium
        FROM hotels h
        LEFT JOIN hotel_facilities hf ON h.hotel_id = hf.hotel_id
        LEFT JOIN facilities f ON hf.facility_id = f.facility_id
        WHERE h.country = 'Morocco'
        GROUP BY h.hotel_id, h.hotel_name, h.city, h.country, h.star_rating, 
                 h.price_category, h.distance_to_stadium
        """
        
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute(query)
        results = cursor.fetchall()
        
        for row in results:
            if row['facilities']:
                row['facilities'] = row['facilities'].split(',')
            else:
                row['facilities'] = []
        
        cursor.close()
        return results