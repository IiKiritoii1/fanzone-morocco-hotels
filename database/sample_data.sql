USE fanzone_hotels;

-- Insert sample hotels
INSERT INTO hotels (hotel_name, city, star_rating, price_category, distance_to_stadium) VALUES
-- Casablanca hotels
('Hotel Casablanca Royale', 'Casablanca', 'FourStar', 'Premium', 2.5),
('Atlas Hotel & Spa', 'Casablanca', 'FiveStar', 'Luxury', 5.1),
('Morocco Palace Hotel', 'Casablanca', 'ThreeStar', 'Standard', 1.8),
('Casablanca Beach Resort', 'Casablanca', 'FourStar', 'Premium', 8.3),

-- Marrakech hotels
('Marrakech Oasis Resort', 'Marrakech', 'FourStar', 'Standard', 3.8),
('Royal Mirage Hotel', 'Marrakech', 'FiveStar', 'Luxury', 2.2),
('Atlas Mountains View Hotel', 'Marrakech', 'ThreeStar', 'Economy', 6.5),
('Palmeraie Palace', 'Marrakech', 'FourStar', 'Premium', 7.1),

-- Rabat hotels
('Rabat Capital Hotel', 'Rabat', 'FourStar', 'Standard', 1.5),
('Ocean View Resort', 'Rabat', 'FiveStar', 'Luxury', 4.3),
('Medina Inn', 'Rabat', 'ThreeStar', 'Economy', 2.8),

-- Agadir hotels
('Agadir Beach Resort', 'Agadir', 'FourStar', 'Premium', 3.2),
('Sun Palace Hotel', 'Agadir', 'FiveStar', 'Luxury', 5.7),
('Atlas Bay Hotel', 'Agadir', 'ThreeStar', 'Standard', 4.1),

-- Tangier hotels
('Tangier City Hotel', 'Tangier', 'FourStar', 'Standard', 2.3),
('Mediterranean View Hotel', 'Tangier', 'FiveStar', 'Luxury', 3.9),
('Port Inn', 'Tangier', 'ThreeStar', 'Economy', 1.7),

-- Fes hotels
('Fes Heritage Hotel', 'Fes', 'FourStar', 'Premium', 2.9),
('Royal Fes Hotel', 'Fes', 'FiveStar', 'Luxury', 4.5),
('Medina Guest House', 'Fes', 'ThreeStar', 'Economy', 1.2);

-- Assign facilities to hotels
INSERT INTO hotel_facilities (hotel_id, facility_id)
SELECT h.hotel_id, f.facility_id 
FROM hotels h, facilities f 
WHERE h.hotel_name = 'Hotel Casablanca Royale' 
AND f.facility_name IN ('WiFi', 'Pool', 'Gym', 'Restaurant', 'Parking');

INSERT INTO hotel_facilities (hotel_id, facility_id)
SELECT h.hotel_id, f.facility_id 
FROM hotels h, facilities f 
WHERE h.hotel_name = 'Atlas Hotel & Spa' 
AND f.facility_name IN ('WiFi', 'Pool', 'Gym', 'Spa', 'Restaurant', 'Bar', 'RoomService');

INSERT INTO hotel_facilities (hotel_id, facility_id)
SELECT h.hotel_id, f.facility_id 
FROM hotels h, facilities f 
WHERE h.hotel_name = 'Marrakech Oasis Resort' 
AND f.facility_name IN ('WiFi', 'Pool', 'Restaurant', 'Parking');

INSERT INTO hotel_facilities (hotel_id, facility_id)
SELECT h.hotel_id, f.facility_id 
FROM hotels h, facilities f 
WHERE h.hotel_name = 'Royal Mirage Hotel' 
AND f.facility_name IN ('WiFi', 'Pool', 'Gym', 'Spa', 'Restaurant', 'Parking', 'Bar', 'RoomService', 'AirportShuttle');