"""
TBO Dataset Loader - Sample data generator for testing
"""

import pandas as pd
import numpy as np
from typing import List, Dict
import json

class TBOSampleGenerator:
    """Generate sample TBO dataset for testing"""
    
    @staticmethod
    def generate_sample_dataset(num_hotels: int = 100) -> pd.DataFrame:
        """Generate sample hotel dataset"""
        
        cities = ['Casablanca', 'Rabat', 'Marrakech', 'Agadir', 'Tangier', 'Fes']
        star_ratings = ['ThreeStar', 'FourStar', 'FiveStar']
        
        # Sample hotel names by city
        hotel_names = {
            'Casablanca': [
                'Casablanca Royale', 'Atlas Hotel & Spa', 'Morocco Palace',
                'Beach Resort', 'City Center Hotel', 'Mohammed V Suites',
                'Atlantic View', 'Business Tower', 'Medina Heritage',
                'Modern Oasis'
            ],
            'Rabat': [
                'Rabat Capital', 'Ocean View Resort', 'Medina Inn',
                'Royal Palace Hotel', 'Parliament Suites', 'River View',
                'Diplomat Hotel', 'City Lights', 'Heritage House',
                'Garden Retreat'
            ],
            'Marrakech': [
                'Marrakech Oasis', 'Royal Mirage', 'Atlas Mountains View',
                'Palmeraie Palace', 'Medina Riad', 'Desert Rose',
                'Jardin Majorelle', 'Koutoubia View', 'Souk Palace',
                'Oasis Resort'
            ],
            'Agadir': [
                'Agadir Beach Resort', 'Sun Palace', 'Atlas Bay',
                'Ocean Breeze', 'Beachfront Hotel', 'Golf Resort',
                'Sunset View', 'Paradise Hotel', 'Coastal Retreat',
                'Bay Palace'
            ],
            'Tangier': [
                'Tangier City Hotel', 'Mediterranean View', 'Port Inn',
                'Strait View', 'European Hotel', 'Kasbah Palace',
                'Portside Hotel', 'Africa View', 'Coastline Resort',
                'Heritage Inn'
            ],
            'Fes': [
                'Fes Heritage Hotel', 'Royal Fes', 'Medina Guest House',
                'Ancient City Hotel', 'Blue Gate Inn', 'Cultural Palace',
                'Traditional Riad', 'Historic Suites', 'Artisan Hotel',
                'Imperial Palace'
            ]
        }
        
        # Facility categories
        all_facilities = [
            'Free WiFi', 'Swimming Pool', 'Fitness Center', 'Restaurant',
            'Free Parking', 'Spa', 'Airport Shuttle', 'Business Center',
            'Bar', 'Room Service', 'Air Conditioning', 'Family Rooms',
            'Pet Friendly', 'Beach Access', 'Conference Rooms',
            'Laundry Service', 'Mini Bar', 'Safe'
        ]
        
        data = []
        
        for i in range(num_hotels):
            city = np.random.choice(cities)
            star = np.random.choice(star_ratings, p=[0.4, 0.4, 0.2])
            
            # Generate hotel name
            name_options = hotel_names[city]
            hotel_name = f"{np.random.choice(name_options)} {np.random.randint(1, 5)}"
            
            # Generate facilities
            num_facilities = np.random.randint(3, 10)
            facilities = list(np.random.choice(all_facilities, num_facilities, replace=False))
            
            # Generate price based on star rating
            if star == 'FiveStar':
                price = np.random.randint(800, 2000)
                price_category = 'Luxury'
            elif star == 'FourStar':
                price = np.random.randint(400, 1000)
                price_category = 'Premium'
            else:
                price = np.random.randint(150, 500)
                price_category = np.random.choice(['Economy', 'Standard'])
            
            # Generate distance to stadium
            distance = np.random.uniform(0.5, 15)
            
            hotel_data = {
                'hotel_code': f'TBO_{1000 + i}',
                'hotel_name': hotel_name,
                'city': city,
                'country': 'Morocco',
                'star_rating': star,
                'price_usd': price,
                'price_category': price_category,
                'facilities': json.dumps(facilities),
                'distance_to_stadium_km': round(distance, 2),
                'latitude': round(31.0 + np.random.uniform(-2, 2), 6),
                'longitude': round(-8.0 + np.random.uniform(-2, 2), 6),
                'description': f"Beautiful hotel in {city} with excellent amenities",
                'contact_email': f'info@{hotel_name.lower().replace(" ", "")}.ma',
                'contact_phone': f'+212 5{np.random.randint(1000, 9999):04d}{np.random.randint(1000, 9999):04d}'
            }
            
            data.append(hotel_data)
        
        df = pd.DataFrame(data)
        return df
    
    @staticmethod
    def save_to_csv(df: pd.DataFrame, filename: str = 'tbo_hotels_morocco_sample.csv'):
        """Save dataset to CSV"""
        df.to_csv(filename, index=False)
        print(f"Saved sample dataset to {filename}")
        return filename
    
    @staticmethod
    def save_to_json(df: pd.DataFrame, filename: str = 'tbo_hotels_morocco_sample.json'):
        """Save dataset to JSON"""
        df.to_json(filename, orient='records', indent=2)
        print(f"Saved sample dataset to {filename}")
        return filename


if __name__ == "__main__":
    # Generate sample dataset
    generator = TBOSampleGenerator()
    df = generator.generate_sample_dataset(150)
    
    # Save to multiple formats
    csv_file = generator.save_to_csv(df)
    json_file = generator.save_to_json(df)
    
    print(f"\nDataset Statistics:")
    print(f"Total hotels: {len(df)}")
    print(f"\nBy City:")
    print(df['city'].value_counts())
    print(f"\nBy Star Rating:")
    print(df['star_rating'].value_counts())
    print(f"\nBy Price Category:")
    print(df['price_category'].value_counts())