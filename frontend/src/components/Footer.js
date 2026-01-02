import React from 'react';
import styled from 'styled-components';
import { FaGithub, FaLinkedin, FaEnvelope, FaFutbol, FaHeart } from 'react-icons/fa';

const FooterContainer = styled.footer`
  background: #2c3e50;
  color: #ecf0f1;
  padding: 2rem;
  margin-top: 3rem;
`;

const FooterContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
`;

const FooterSection = styled.div`
  h3 {
    color: #3498db;
    margin-bottom: 1rem;
    font-size: 1.2rem;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  
  p {
    line-height: 1.6;
    color: #bdc3c7;
  }
  
  ul {
    list-style: none;
    padding: 0;
    
    li {
      margin-bottom: 0.5rem;
      display: flex;
      align-items: center;
      gap: 8px;
      color: #bdc3c7;
      
      &:before {
        content: '•';
        color: #3498db;
        font-weight: bold;
      }
    }
  }
`;

const SocialLinks = styled.div`
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
  
  a {
    color: #ecf0f1;
    font-size: 1.5rem;
    transition: color 0.3s ease;
    
    &:hover {
      color: #3498db;
    }
  }
`;

const Copyright = styled.div`
  text-align: center;
  margin-top: 2rem;
  padding-top: 2rem;
  border-top: 1px solid #34495e;
  color: #95a5a6;
  font-size: 0.9rem;
  
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
`;

function Footer() {
  return (
    <FooterContainer>
      <FooterContent>
        <FooterSection>
          <h3><FaFutbol /> FanZone Morocco</h3>
          <p>
            Your trusted partner for finding the perfect accommodation during 
            CAN 2025 and World Cup 2030 in Morocco. Powered by AI recommendations 
            and real hotel data.
          </p>
          <SocialLinks>
            <a href="https://github.com" target="_blank" rel="noopener noreferrer">
              <FaGithub />
            </a>
            <a href="https://linkedin.com" target="_blank" rel="noopener noreferrer">
              <FaLinkedin />
            </a>
            <a href="mailto:info@fanzonemorocco.com">
              <FaEnvelope />
            </a>
          </SocialLinks>
        </FooterSection>
        
        <FooterSection>
          <h3>Quick Links</h3>
          <ul>
            <li>Hotel Recommendations</li>
            <li>City Guides</li>
            <li>Stadium Information</li>
            <li>Travel Tips</li>
            <li>Booking Partners</li>
          </ul>
        </FooterSection>
        
        <FooterSection>
          <h3>Host Cities</h3>
          <ul>
            <li>Casablanca - Stade Mohammed V</li>
            <li>Rabat - Stade Moulay Abdallah</li>
            <li>Marrakech - Stade de Marrakech</li>
            <li>Agadir - Stade Adrar</li>
            <li>Tangier - Stade Ibn Batouta</li>
            <li>Fes - Stade de Fès</li>
          </ul>
        </FooterSection>
        
        <FooterSection>
          <h3>Contact Information</h3>
          <p>
            For partnership inquiries or support:
            <br />
            Email: support@fanzonemorocco.com
            <br />
            Phone: +212 5 XX XX XX XX
            <br />
            Address: Casablanca, Morocco
          </p>
        </FooterSection>
      </FooterContent>
      
      <Copyright>
        Made with <FaHeart style={{ color: '#e74c3c' }} /> for football fans visiting Morocco
        <br />
        © 2024 FanZone Morocco. All rights reserved.
      </Copyright>
    </FooterContainer>
  );
}

export default Footer;