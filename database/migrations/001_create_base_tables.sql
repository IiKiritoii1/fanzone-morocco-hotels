-- Migration: 001_create_base_tables.sql
-- Description: Create base tables for FanZone Morocco hotel recommendation system

START TRANSACTION;

-- Create hotels table
CREATE TABLE IF NOT EXISTS hotels (
    hotel_id INT PRIMARY KEY AUTO_INCREMENT,
    hotel_code VARCHAR(50) UNIQUE NOT NULL COMMENT 'Original TBO dataset hotel code',
    hotel_name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) DEFAULT 'Morocco',
    star_rating ENUM('ThreeStar', 'FourStar', 'FiveStar') NOT NULL,
    price_category ENUM('Economy', 'Standard', 'Premium', 'Luxury') NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    distance_to_stadium DECIMAL(5,2) NOT NULL DEFAULT 5.0,
    average_price DECIMAL(10,2) COMMENT 'Average nightly price in MAD',
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    website_url VARCHAR(500),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_city (city),
    INDEX idx_star_rating (star_rating),
    INDEX idx_price_category (price_category),
    INDEX idx_location (city, star_rating, price_category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create facilities table
CREATE TABLE IF NOT EXISTS facilities (
    facility_id INT PRIMARY KEY AUTO_INCREMENT,
    facility_code VARCHAR(50) UNIQUE COMMENT 'Original TBO facility code',
    facility_name VARCHAR(100) UNIQUE NOT NULL,
    facility_category ENUM('Basic', 'Leisure', 'Service', 'Business', 'Special') NOT NULL,
    icon_name VARCHAR(50),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create hotel_facilities junction table
CREATE TABLE IF NOT EXISTS hotel_facilities (
    hotel_id INT NOT NULL,
    facility_id INT NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (hotel_id, facility_id),
    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
    FOREIGN KEY (facility_id) REFERENCES facilities(facility_id) ON DELETE CASCADE,
    INDEX idx_hotel_facility (hotel_id, facility_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create stadiums table
CREATE TABLE IF NOT EXISTS stadiums (
    stadium_id INT PRIMARY KEY AUTO_INCREMENT,
    stadium_name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    capacity INT,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    home_teams JSON COMMENT 'JSON array of team names',
    built_year YEAR,
    last_renovation YEAR,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_stadium_city (stadium_name, city),
    INDEX idx_stadium_city (city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create user_searches table (for analytics)
CREATE TABLE IF NOT EXISTS user_searches (
    search_id INT PRIMARY KEY AUTO_INCREMENT,
    session_id VARCHAR(100),
    city VARCHAR(100),
    budget_level VARCHAR(50),
    preferred_stars VARCHAR(50),
    preferred_facilities JSON,
    ip_address VARCHAR(45),
    user_agent TEXT,
    search_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    result_count INT,
    processing_time_ms INT,
    INDEX idx_search_city (city),
    INDEX idx_search_timestamp (search_timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create recommendation_logs table
CREATE TABLE IF NOT EXISTS recommendation_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    search_id INT,
    hotel_id INT,
    rank_position INT,
    similarity_score DECIMAL(5,4),
    explanation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (search_id) REFERENCES user_searches(search_id) ON DELETE SET NULL,
    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
    INDEX idx_log_search (search_id),
    INDEX idx_log_hotel (hotel_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

COMMIT;