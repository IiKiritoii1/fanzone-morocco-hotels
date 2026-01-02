import React, { useState } from 'react';
import styled from 'styled-components';
import { FaSearch, FaMoneyBillWave, FaStar, FaCity, FaWifi, FaSwimmingPool, FaDumbbell, FaUtensils, FaParking } from 'react-icons/fa';

const FormContainer = styled.div`
  background: white;
  border-radius: 15px;
  padding: 2rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
`;

const FormTitle = styled.h2`
  color: #2c3e50;
  margin-bottom: 1.5rem;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
`;

const FormGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 1.5rem;
`;

const FormGroup = styled.div`
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
`;

const Label = styled.label`
  font-weight: 600;
  color: #34495e;
  display: flex;
  align-items: center;
  gap: 8px;
`;

const StyledSelect = styled.select`
  padding: 12px;
  border: 2px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
  background: white;
  
  &:hover {
    border-color: #3498db;
  }
  
  &:focus {
    outline: none;
    border-color: #3498db;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.2);
  }
`;

const FacilityGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
`;

const FacilityLabel = styled.label`
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px;
  background: ${props => props.selected ? '#3498db' : '#f8f9fa'};
  color: ${props => props.selected ? 'white' : '#333'};
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
  
  &:hover {
    background: #3498db;
    color: white;
  }
  
  input {
    display: none;
  }
`;

const SubmitButton = styled.button`
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  color: white;
  border: none;
  padding: 1rem 2rem;
  border-radius: 10px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin: 0 auto;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  width: 200px;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(52, 152, 219, 0.4);
  }
  
  &:disabled {
    background: #95a5a6;
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
  }
`;

const SearchForm = ({ onSubmit }) => {
  const [formData, setFormData] = useState({
    city: '',
    budget: '',
    starRating: '',
    facilities: []
  });

  const cities = [
    { value: 'Casablanca', label: 'Casablanca' },
    { value: 'Rabat', label: 'Rabat' },
    { value: 'Marrakech', label: 'Marrakech' },
    { value: 'Agadir', label: 'Agadir' },
    { value: 'Tangier', label: 'Tangier' },
    { value: 'Fes', label: 'Fes' }
  ];

  const budgetOptions = [
    { value: 'low', label: 'Low Budget' },
    { value: 'medium', label: 'Medium Budget' },
    { value: 'high', label: 'High Budget' }
  ];

  const starOptions = [
    { value: 'ThreeStar', label: '⭐ 3 Stars' },
    { value: 'FourStar', label: '⭐⭐ 4 Stars' },
    { value: 'FiveStar', label: '⭐⭐⭐ 5 Stars' }
  ];

  const facilityOptions = [
    { value: 'WiFi', label: 'WiFi', icon: <FaWifi /> },
    { value: 'Pool', label: 'Swimming Pool', icon: <FaSwimmingPool /> },
    { value: 'Gym', label: 'Gym', icon: <FaDumbbell /> },
    { value: 'Restaurant', label: 'Restaurant', icon: <FaUtensils /> },
    { value: 'Parking', label: 'Parking', icon: <FaParking /> },
    { value: 'Spa', label: 'Spa' },
    { value: 'AirportShuttle', label: 'Airport Shuttle' },
    { value: 'BusinessCenter', label: 'Business Center' },
    { value: 'Bar', label: 'Bar' },
    { value: 'RoomService', label: 'Room Service' }
  ];

  const handleFacilityToggle = (facility) => {
    setFormData(prev => ({
      ...prev,
      facilities: prev.facilities.includes(facility)
        ? prev.facilities.filter(f => f !== facility)
        : [...prev.facilities, facility]
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  const isFormValid = formData.city && formData.budget && formData.starRating;

  return (
    <FormContainer>
      <FormTitle>
        <FaSearch /> Find Your Perfect Football Stay
      </FormTitle>
      <form onSubmit={handleSubmit}>
        <FormGrid>
          <FormGroup>
            <Label><FaCity /> Select City</Label>
            <StyledSelect
              value={formData.city}
              onChange={(e) => setFormData({...formData, city: e.target.value})}
            >
              <option value="">Choose your city...</option>
              {cities.map(city => (
                <option key={city.value} value={city.value}>
                  {city.label}
                </option>
              ))}
            </StyledSelect>
          </FormGroup>

          <FormGroup>
            <Label><FaMoneyBillWave /> Budget Level</Label>
            <StyledSelect
              value={formData.budget}
              onChange={(e) => setFormData({...formData, budget: e.target.value})}
            >
              <option value="">Select your budget...</option>
              {budgetOptions.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </StyledSelect>
          </FormGroup>

          <FormGroup>
            <Label><FaStar /> Star Rating</Label>
            <StyledSelect
              value={formData.starRating}
              onChange={(e) => setFormData({...formData, starRating: e.target.value})}
            >
              <option value="">Preferred star rating...</option>
              {starOptions.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </StyledSelect>
          </FormGroup>
        </FormGrid>

        <div>
          <Label>Preferred Facilities</Label>
          <FacilityGrid>
            {facilityOptions.map(facility => (
              <FacilityLabel
                key={facility.value}
                selected={formData.facilities.includes(facility.value)}
              >
                {facility.icon || <FaWifi />}
                <input
                  type="checkbox"
                  checked={formData.facilities.includes(facility.value)}
                  onChange={() => handleFacilityToggle(facility.value)}
                />
                {facility.label}
              </FacilityLabel>
            ))}
          </FacilityGrid>
        </div>

        <SubmitButton type="submit" disabled={!isFormValid}>
          <FaSearch /> Find Hotels
        </SubmitButton>
      </form>
    </FormContainer>
  );
};

export default SearchForm;