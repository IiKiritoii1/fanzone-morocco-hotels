-- Migration: 002_insert_stadiums_data.sql
-- Description: Insert stadium data for Moroccan host cities

START TRANSACTION;

-- Insert stadium data
INSERT INTO stadiums (stadium_name, city, capacity, latitude, longitude, home_teams, built_year, description) VALUES
('Stade Mohammed V', 'Casablanca', 67000, 33.5731, -7.5898, '["Raja CA", "Wydad AC"]', 1955, 'Main stadium for CASABLANCA, will host major CAN 2025 and World Cup 2030 matches'),
('Stade Moulay Abdallah', 'Rabat', 53000, 33.9692, -6.8603, '["FAR Rabat", "FUS Rabat"]', 1983, 'Olympic complex in RABAT, recently renovated for international competitions'),
('Stade de Marrakech', 'Marrakech', 45240, 31.7099, -7.9835, '["Kawkab Marrakech"]', 2011, 'Modern stadium in MARRAKECH with excellent facilities'),
('Stade Adrar', 'Agadir', 45380, 30.4189, -9.5766, '["Hassania Agadir"]', 2013, 'New stadium in AGADIR with sea view, built for 2013 CAF Cup'),
('Stade Ibn Batouta', 'Tangier', 65000, 35.7595, -5.8340, '["Ittihad Tanger"]', 2011, 'Largest stadium in North Africa, located in TANGIER'),
('Stade de Fès', 'Fes', 45000, 34.0331, -5.0003, '["MAS Fez", "Wydad Fez"]', 2007, 'Modern stadium in FES, host of 2013 FIFA Club World Cup');

COMMIT;