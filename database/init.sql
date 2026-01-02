-- Create database
CREATE DATABASE IF NOT EXISTS fanzone_hotels;
USE fanzone_hotels;

-- Hotels table
CREATE TABLE IF NOT EXISTS hotels (
    hotel_id INT PRIMARY KEY AUTO_INCREMENT,
    hotel_name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) DEFAULT 'Morocco',
    star_rating ENUM('ThreeStar', 'FourStar', 'FiveStar') NOT NULL,
    price_category ENUM('Economy', 'Standard', 'Premium', 'Luxury') NOT NULL,
    distance_to_stadium DECIMAL(5,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Facilities table
CREATE TABLE IF NOT EXISTS facilities (
    facility_id INT PRIMARY KEY AUTO_INCREMENT,
    facility_name VARCHAR(50) UNIQUE NOT NULL
);

-- Hotel-Facilities junction table
CREATE TABLE IF NOT EXISTS hotel_facilities (
    hotel_id INT,
    facility_id INT,
    PRIMARY KEY (hotel_id, facility_id),
    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
    FOREIGN KEY (facility_id) REFERENCES facilities(facility_id) ON DELETE CASCADE
);

-- Insert facilities
INSERT IGNORE INTO facilities (facility_name) VALUES
('WiFi'),
('Pool'),
('Gym'),
('Restaurant'),
('Parking'),
('Spa'),
('AirportShuttle'),
('BusinessCenter'),
('Bar'),
('RoomService');

-- Create indexes for performance
CREATE INDEX idx_hotel_city ON hotels(city);
CREATE INDEX idx_hotel_stars ON hotels(star_rating);
CREATE INDEX idx_hotel_price ON hotels(price_category);