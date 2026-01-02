import React from 'react';
import styled from 'styled-components';
import { FaStar, FaMapMarkerAlt, FaRulerHorizontal, FaCheckCircle, FaPercentage } from 'react-icons/fa';

const RecommendationsContainer = styled.div`
  margin-top: 2rem;
`;

const RecommendationCard = styled.div`
  background: white;
  border-radius: 15px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1);
  border-left: 5px solid #3498db;
  position: relative;
  animation: fadeIn 0.5s ease-out;
  
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
  }
`;

const HotelHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
`;

const HotelName = styled.h3`
  color: #2c3e50;
  margin: 0;
  font-size: 1.3rem;
`;

const HotelStars = styled.div`
  color: #f39c12;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.9rem;
`;

const HotelDetails = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 10px;
`;

const DetailItem = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  color: #34495e;
`;

const FacilitiesList = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 1rem 0;
`;

const FacilityTag = styled.span`
  background: #e3f2fd;
  color: #1976d2;
  padding: 5px 10px;
  border-radius: 20px;
  font-size: 0.85rem;
  display: inline-flex;
  align-items: center;
  gap: 5px;
`;

const ExplanationBox = styled.div`
  background: #f0f7ff;
  padding: 1rem;
  border-radius: 10px;
  margin-top: 1rem;
  border-left: 3px solid #3498db;
  font-style: italic;
  color: #2c3e50;
  line-height: 1.5;
`;

const MatchScore = styled.div`
  position: absolute;
  top: -10px;
  right: -10px;
  background: linear-gradient(135deg, #2ecc71, #27ae60);
  color: white;
  padding: 5px 15px;
  border-radius: 20px;
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 5px;
  box-shadow: 0 3px 10px rgba(46, 204, 113, 0.3);
  z-index: 1;
`;

const HotelRecommendations = ({ recommendations }) => {
  if (!recommendations || recommendations.length === 0) {
    return null;
  }

  return (
    <RecommendationsContainer>
      <h2 style={{ color: '#2c3e50', marginBottom: '1.5rem' }}>
        🏨 Top Hotel Recommendations ({recommendations.length} found)
      </h2>
      
      {recommendations.map((hotel, index) => (
        <RecommendationCard key={hotel.hotel_id || index}>
          <MatchScore>
            <FaPercentage /> {Math.round((hotel.similarity_score || 0) * 100)}% Match
          </MatchScore>
          
          <HotelHeader>
            <div>
              <HotelName>{hotel.hotel_name}</HotelName>
              <HotelStars>
                {Array.from({ length: parseInt(hotel.star_rating?.[0] || '3') }).map((_, i) => (
                  <FaStar key={i} />
                ))}
                <span>{hotel.star_rating || 'ThreeStar'}</span>
              </HotelStars>
            </div>
            <div style={{ 
              color: hotel.price_category === 'Luxury' ? '#e74c3c' : 
                      hotel.price_category === 'Premium' ? '#3498db' : 
                      hotel.price_category === 'Standard' ? '#2ecc71' : '#f39c12',
              fontWeight: 'bold',
              fontSize: '1.1rem'
            }}>
              {hotel.price_category || 'Standard'}
            </div>
          </HotelHeader>
          
          <HotelDetails>
            <DetailItem>
              <FaMapMarkerAlt /> {hotel.city || 'Unknown'}, {hotel.country || 'Morocco'}
            </DetailItem>
            <DetailItem>
              <FaRulerHorizontal /> {hotel.distance_to_stadium?.toFixed(1) || '5.0'} km to stadium
            </DetailItem>
          </HotelDetails>
          
          <div>
            <h4 style={{ marginBottom: '0.5rem', color: '#34495e', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FaCheckCircle style={{ color: '#2ecc71' }} />
              Facilities
            </h4>
            <FacilitiesList>
              {(hotel.facilities || []).map((facility, idx) => (
                <FacilityTag key={idx}>
                  {facility}
                </FacilityTag>
              ))}
            </FacilitiesList>
          </div>
          
          <ExplanationBox>
            💡 {hotel.explanation || 'This hotel matches your preferences well.'}
          </ExplanationBox>
        </RecommendationCard>
      ))}
    </RecommendationsContainer>
  );
};

export default HotelRecommendations;