"""
Database connection and query tests
"""

import pytest
import mysql.connector
from unittest.mock import Mock, patch
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend/ai_service'))

from database import DatabaseManager


class TestDatabaseManager:
    """Test cases for DatabaseManager"""
    
    def setup_method(self):
        """Setup before each test"""
        self.db_config = {
            'host': 'localhost',
            'database': 'test_fanzone',
            'user': 'root',
            'password': 'password'
        }
        self.db_manager = DatabaseManager()
    
    @patch('database.mysql.connector.connect')
    def test_connect_success(self, mock_connect):
        """Test successful database connection"""
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_connect.return_value = mock_connection
        
        result = self.db_manager.connect()
        
        assert result is True
        mock_connect.assert_called_once()
    
    @patch('database.mysql.connector.connect')
    def test_connect_failure(self, mock_connect):
        """Test database connection failure"""
        mock_connect.side_effect = mysql.connector.Error("Connection failed")
        
        result = self.db_manager.connect()
        
        assert result is False
        mock_connect.assert_called_once()
    
    @patch('database.mysql.connector.connect')
    def test_disconnect(self, mock_connect):
        """Test disconnecting from database"""
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_connect.return_value = mock_connection
        
        self.db_manager.connect()
        self.db_manager.disconnect()
        
        mock_connection.close.assert_called_once()
    
    @patch('database.mysql.connector.connect')
    def test_get_hotels_by_city(self, mock_connect):
        """Test retrieving hotels by city"""
        # Mock connection and cursor
        mock_connection = Mock()
        mock_cursor = Mock()
        
        mock_connection.is_connected.return_value = True
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # Mock query results
        mock_results = [
            {
                'hotel_id': 1,
                'hotel_name': 'Test Hotel',
                'city': 'Casablanca',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Premium',
                'facilities': 'WiFi,Pool,Gym',
                'distance_to_stadium': 2.5
            }
        ]
        
        mock_cursor.fetchall.return_value = mock_results
        
        # Connect and test
        self.db_manager.connect()
        results = self.db_manager.get_hotels_by_city('Casablanca')
        
        # Verify results
        assert len(results) == 1
        assert results[0]['hotel_name'] == 'Test Hotel'
        assert results[0]['city'] == 'Casablanca'
        assert isinstance(results[0]['facilities'], list)
        assert 'WiFi' in results[0]['facilities']
        assert 'Pool' in results[0]['facilities']
        assert 'Gym' in results[0]['facilities']
        
        # Verify query was called correctly
        mock_cursor.execute.assert_called_once()
        args, kwargs = mock_cursor.execute.call_args
        assert 'Casablanca' in args[1]
    
    @patch('database.mysql.connector.connect')
    def test_get_hotels_by_city_no_facilities(self, mock_connect):
        """Test retrieving hotels with no facilities"""
        mock_connection = Mock()
        mock_cursor = Mock()
        
        mock_connection.is_connected.return_value = True
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # Mock results with NULL facilities
        mock_results = [
            {
                'hotel_id': 1,
                'hotel_name': 'Test Hotel',
                'city': 'Casablanca',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Premium',
                'facilities': None,  # NULL facilities
                'distance_to_stadium': 2.5
            }
        ]
        
        mock_cursor.fetchall.return_value = mock_results
        
        self.db_manager.connect()
        results = self.db_manager.get_hotels_by_city('Casablanca')
        
        assert len(results) == 1
        assert results[0]['facilities'] == []  # Should be empty list, not None
    
    @patch('database.mysql.connector.connect')
    def test_get_all_hotels(self, mock_connect):
        """Test retrieving all hotels"""
        mock_connection = Mock()
        mock_cursor = Mock()
        
        mock_connection.is_connected.return_value = True
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # Mock multiple results
        mock_results = [
            {
                'hotel_id': 1,
                'hotel_name': 'Hotel 1',
                'city': 'Casablanca',
                'country': 'Morocco',
                'star_rating': 'FourStar',
                'price_category': 'Premium',
                'facilities': 'WiFi,Pool',
                'distance_to_stadium': 2.5
            },
            {
                'hotel_id': 2,
                'hotel_name': 'Hotel 2',
                'city': 'Marrakech',
                'country': 'Morocco',
                'star_rating': 'FiveStar',
                'price_category': 'Luxury',
                'facilities': 'WiFi,Pool,Gym,Spa',
                'distance_to_stadium': 3.2
            }
        ]
        
        mock_cursor.fetchall.return_value = mock_results
        
        self.db_manager.connect()
        results = self.db_manager.get_all_hotels()
        
        assert len(results) == 2
        assert all(hotel['country'] == 'Morocco' for hotel in results)
        
        # Check facilities parsing
        assert len(results[0]['facilities']) == 2
        assert len(results[1]['facilities']) == 4
    
    @patch('database.mysql.connector.connect')
    def test_database_error_handling(self, mock_connect):
        """Test error handling during database operations"""
        mock_connection = Mock()
        mock_cursor = Mock()
        
        mock_connection.is_connected.return_value = True
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # Simulate database error during query execution
        mock_cursor.execute.side_effect = mysql.connector.Error("Query failed")
        
        self.db_manager.connect()
        
        # Should raise exception
        with pytest.raises(mysql.connector.Error):
            self.db_manager.get_hotels_by_city('Casablanca')
    
    def test_environment_variables(self, monkeypatch):
        """Test that environment variables are used correctly"""
        # Set environment variables
        monkeypatch.setenv('DB_HOST', 'test_host')
        monkeypatch.setenv('DB_NAME', 'test_db')
        monkeypatch.setenv('DB_USER', 'test_user')
        monkeypatch.setenv('DB_PASSWORD', 'test_pass')
        
        # Create new instance to pick up env vars
        db_manager = DatabaseManager()
        
        # These would be used when connect() is called
        with patch('database.mysql.connector.connect') as mock_connect:
            mock_connection = Mock()
            mock_connection.is_connected.return_value = True
            mock_connect.return_value = mock_connection
            
            db_manager.connect()
            
            # Check that connect was called with environment variables
            mock_connect.assert_called_once()
            call_kwargs = mock_connect.call_args[1]
            
            assert call_kwargs.get('host') == 'test_host'
            assert call_kwargs.get('database') == 'test_db'
            assert call_kwargs.get('user') == 'test_user'
            assert call_kwargs.get('password') == 'test_pass'


class TestDatabaseQueries:
    """Test specific database queries"""
    
    @patch('database.mysql.connector.connect')
    def test_query_structure(self, mock_connect):
        """Test the structure of SQL queries"""
        mock_connection = Mock()
        mock_cursor = Mock()
        
        mock_connection.is_connected.return_value = True
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        mock_cursor.fetchall.return_value = []
        
        db_manager = DatabaseManager()
        db_manager.connect()
        
        # Test get_hotels_by_city query
        db_manager.get_hotels_by_city('Casablanca')
        
        # Get the executed query
        mock_cursor.execute.assert_called_once()
        executed_query = mock_cursor.execute.call_args[0][0]
        
        # Verify query structure
        assert 'SELECT' in executed_query
        assert 'FROM hotels h' in executed_query
        assert 'LEFT JOIN hotel_facilities hf' in executed_query
        assert 'LEFT JOIN facilities f' in executed_query
        assert 'WHERE h.city = %s' in executed_query
        assert 'GROUP BY' in executed_query
    
    @patch('database.mysql.connector.connect')
    def test_empty_results(self, mock_connect):
        """Test handling of empty results"""
        mock_connection = Mock()
        mock_cursor = Mock()
        
        mock_connection.is_connected.return_value = True
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # Return empty list
        mock_cursor.fetchall.return_value = []
        
        db_manager = DatabaseManager()
        db_manager.connect()
        
        results = db_manager.get_hotels_by_city('UnknownCity')
        
        assert results == []  # Should return empty list, not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])