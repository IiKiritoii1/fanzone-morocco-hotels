import React, { useState } from 'react';
import styled from 'styled-components';
import axios from 'axios';
import Header from './components/Header';
import Footer from './components/Footer';
import SearchForm from './components/SearchForm';
import HotelRecommendations from './components/HotelRecommendations';

const AppContainer = styled.div`
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
`;

const MainContent = styled.main`
  flex: 1;
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  padding: 2rem;
`;

const LoadingContainer = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 3rem;
  text-align: center;
  
  .spinner {
    width: 50px;
    height: 50px;
    border: 4px solid #f3f3f3;
    border-top: 4px solid #3498db;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin-bottom: 1rem;
  }
  
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;

const ErrorMessage = styled.div`
  background-color: #ffeaea;
  color: #c0392b;
  padding: 1rem;
  border-radius: 8px;
  margin: 1rem 0;
  text-align: center;
  border-left: 4px solid #c0392b;
`;

const WelcomeMessage = styled.div`
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 15px;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
  margin: 2rem 0;
  
  h3 {
    color: #2c3e50;
    margin-bottom: 1rem;
  }
  
  p {
    color: #666;
    line-height: 1.6;
    max-width: 600px;
    margin: 0 auto;
  }
`;

function App() {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async (searchData) => {
    setLoading(true);
    setError(null);
    setRecommendations([]);
    
    try {
      const response = await axios.post('http://localhost:8000/api/recommend-hotels', {
        city: searchData.city,
        budget: searchData.budget,
        preferred_stars: searchData.starRating,
        preferred_facilities: searchData.facilities
      });
      
      console.log('API Response:', response.data);
      setRecommendations(response.data.recommendations || []);
    } catch (err) {
      console.error('API Error:', err);
      setError(err.response?.data?.detail || 'An error occurred while fetching recommendations');
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppContainer>
      <Header />
      <MainContent>
        <SearchForm onSubmit={handleSearch} />
        
        {loading && (
          <LoadingContainer>
            <div className="spinner"></div>
            <h3>Finding the best hotels for your football journey...</h3>
            <p>Our AI is analyzing thousands of options to match your preferences ⚽✨</p>
          </LoadingContainer>
        )}
        
        {error && (
          <ErrorMessage>
            <strong>Oops!</strong> {error}
          </ErrorMessage>
        )}
        
        {!loading && !error && recommendations.length > 0 && (
          <HotelRecommendations recommendations={recommendations} />
        )}
        
        {!loading && !error && recommendations.length === 0 && (
          <WelcomeMessage>
            <h3>🎉 Welcome to FanZone Morocco! ⚽</h3>
            <p>
              Get ready for the ultimate football experience! Use our AI-powered recommendation 
              system to find the perfect hotel for CAN 2025 and World Cup 2030. 
              Simply select your city, budget, preferred star rating, and desired facilities 
              to discover hotels that match your football adventure.
            </p>
            <p style={{ marginTop: '1rem', color: '#3498db', fontWeight: 'bold' }}>
              ↓ Start your search above ↓
            </p>
          </WelcomeMessage>
        )}
      </MainContent>
      <Footer />
    </AppContainer>
  );
}

export default App;