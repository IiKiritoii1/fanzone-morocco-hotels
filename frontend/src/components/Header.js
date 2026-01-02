import React from 'react';
import styled from 'styled-components';
import { FaFutbol, FaHotel, FaMapMarkerAlt } from 'react-icons/fa';

const HeaderContainer = styled.header`
  background: linear-gradient(135deg, #1a5276 0%, #2c3e50 100%);
  color: white;
  padding: 1.5rem 2rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
`;

const HeaderContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
`;

const Logo = styled.div`
  display: flex;
  align-items: center;
  gap: 15px;
`;

const LogoIcon = styled.div`
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
`;

const LogoText = styled.div`
  h1 {
    margin: 0;
    font-size: 1.8rem;
    background: linear-gradient(to right, #fff, #f1c40f);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  p {
    margin: 5px 0 0;
    font-size: 0.9rem;
    color: #ecf0f1;
    opacity: 0.9;
  }
`;

const Tagline = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(255, 255, 255, 0.1);
  padding: 10px 20px;
  border-radius: 25px;
  backdrop-filter: blur(10px);
  font-size: 0.9rem;
`;

const Cities = styled.div`
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
  justify-content: center;
  margin-top: 10px;
`;

const CityTag = styled.span`
  background: rgba(52, 152, 219, 0.2);
  padding: 3px 10px;
  border-radius: 15px;
  font-size: 0.8rem;
  color: #3498db;
`;

function Header() {
  const cities = ['Casablanca', 'Rabat', 'Marrakech', 'Agadir', 'Tangier', 'Fes'];
  
  return (
    <HeaderContainer>
      <HeaderContent>
        <Logo>
          <LogoIcon>
            <FaFutbol />
          </LogoIcon>
          <LogoText>
            <h1>FanZone Morocco</h1>
            <p>Hotel Recommendation System for CAN 2025 & World Cup 2030</p>
            <Cities>
              {cities.map(city => (
                <CityTag key={city}>
                  <FaMapMarkerAlt style={{ marginRight: '5px', fontSize: '0.7rem' }} />
                  {city}
                </CityTag>
              ))}
            </Cities>
          </LogoText>
        </Logo>
        
        <Tagline>
          <FaHotel style={{ color: '#f1c40f' }} />
          <span>Find Your Perfect Football Stay ⚽</span>
        </Tagline>
      </HeaderContent>
    </HeaderContainer>
  );
}

export default Header;