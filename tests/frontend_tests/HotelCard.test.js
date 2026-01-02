import React from 'react';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom/extend-expect';
import HotelCard from '../../frontend/src/components/HotelCard';

// Mock react-icons
jest.mock('react-icons/fa', () => ({
  FaStar: () => <span data-testid="icon-star">⭐</span>,
  FaMapMarkerAlt: () => <span data-testid="icon-location">📍</span>,
  FaRulerHorizontal: () => <span data-testid="icon-distance">📏</span>,
  FaCheckCircle: () => <span data-testid="icon-check">✓</span>,
  FaPercentage: () => <span data-testid="icon-percentage">%</span>,
}));

describe('HotelCard Component', () => {
  const mockHotel = {
    hotel_id: 1,
    hotel_name: 'Test Hotel',
    city: 'Casablanca',
    country: 'Morocco',
    star_rating: 'FourStar',
    facilities: ['WiFi', 'Pool', 'Gym', 'Restaurant', 'Parking'],
    distance_to_stadium: 2.5,
    similarity_score: 0.92,
    price_category: 'Premium',
    explanation: 'This hotel is a perfect match for your preferences with excellent facilities and proximity to the stadium.',
  };

  test('renders hotel information correctly', () => {
    render(<HotelCard hotel={mockHotel} />);
    
    // Check hotel name
    expect(screen.getByText('Test Hotel')).toBeInTheDocument();
    
    // Check city and country
    expect(screen.getByText('Casablanca, Morocco')).toBeInTheDocument();
    
    // Check star rating
    expect(screen.getByText('FourStar')).toBeInTheDocument();
    
    // Check distance to stadium
    expect(screen.getByText('2.5 km to stadium')).toBeInTheDocument();
    
    // Check price category
    expect(screen.getByText('Premium')).toBeInTheDocument();
    
    // Check match score
    expect(screen.getByText('92% Match')).toBeInTheDocument();
    
    // Check explanation
    expect(screen.getByText(/This hotel is a perfect match/)).toBeInTheDocument();
  });

  test('displays all facilities', () => {
    render(<HotelCard hotel={mockHotel} />);
    
    // Check each facility is displayed
    expect(screen.getByText('WiFi')).toBeInTheDocument();
    expect(screen.getByText('Pool')).toBeInTheDocument();
    expect(screen.getByText('Gym')).toBeInTheDocument();
    expect(screen.getByText('Restaurant')).toBeInTheDocument();
    expect(screen.getByText('Parking')).toBeInTheDocument();
  });

  test('formats similarity score as percentage', () => {
    const hotelWithDifferentScore = {
      ...mockHotel,
      similarity_score: 0.756, // 75.6%
    };
    
    render(<HotelCard hotel={hotelWithDifferentScore} />);
    
    // Should round to nearest whole number
    expect(screen.getByText('76% Match')).toBeInTheDocument();
  });

  test('handles different star ratings', () => {
    const fiveStarHotel = {
      ...mockHotel,
      star_rating: 'FiveStar',
    };
    
    const threeStarHotel = {
      ...mockHotel,
      star_rating: 'ThreeStar',
    };
    
    // Test FiveStar
    const { rerender } = render(<HotelCard hotel={fiveStarHotel} />);
    expect(screen.getByText('FiveStar')).toBeInTheDocument();
    
    // Test ThreeStar
    rerender(<HotelCard hotel={threeStarHotel} />);
    expect(screen.getByText('ThreeStar')).toBeInTheDocument();
  });

  test('displays different price categories with appropriate styling', () => {
    const luxuryHotel = {
      ...mockHotel,
      price_category: 'Luxury',
    };
    
    const standardHotel = {
      ...mockHotel,
      price_category: 'Standard',
    };
    
    const economyHotel = {
      ...mockHotel,
      price_category: 'Economy',
    };
    
    // Test Luxury (should have different color)
    const { rerender, container } = render(<HotelCard hotel={luxuryHotel} />);
    const luxuryPriceElement = screen.getByText('Luxury');
    expect(luxuryPriceElement).toHaveStyle('color: #e74c3c');
    
    // Test Standard
    rerender(<HotelCard hotel={standardHotel} />);
    const standardPriceElement = screen.getByText('Standard');
    expect(standardPriceElement).toHaveStyle('color: #2ecc71');
    
    // Test Economy
    rerender(<HotelCard hotel={economyHotel} />);
    const economyPriceElement = screen.getByText('Economy');
    expect(economyPriceElement).toHaveStyle('color: #f39c12');
  });

  test('handles hotel with no facilities', () => {
    const hotelWithoutFacilities = {
      ...mockHotel,
      facilities: [],
    };
    
    render(<HotelCard hotel={hotelWithoutFacilities} />);
    
    // Should not crash, just not display facilities
    expect(screen.queryByText('WiFi')).not.toBeInTheDocument();
    expect(screen.queryByText('Pool')).not.toBeInTheDocument();
  });

  test('displays correct number of star icons', () => {
    const fiveStarHotel = {
      ...mockHotel,
      star_rating: 'FiveStar',
    };
    
    render(<HotelCard hotel={fiveStarHotel} />);
    
    // Should display 5 star icons
    const starIcons = screen.getAllByTestId('icon-star');
    expect(starIcons).toHaveLength(5);
  });

  test('formats distance correctly', () => {
    const hotelWithDecimalDistance = {
      ...mockHotel,
      distance_to_stadium: 3.14159,
    };
    
    render(<HotelCard hotel={hotelWithDecimalDistance} />);
    
    // Should display with 2 decimal places
    expect(screen.getByText('3.14 km to stadium')).toBeInTheDocument();
  });

  test('handles very low similarity score', () => {
    const hotelWithLowScore = {
      ...mockHotel,
      similarity_score: 0.123,
    };
    
    render(<HotelCard hotel={hotelWithLowScore} />);
    
    // Should display as 12% Match (rounded)
    expect(screen.getByText('12% Match')).toBeInTheDocument();
  });

  test('displays all required icons', () => {
    render(<HotelCard hotel={mockHotel} />);
    
    expect(screen.getByTestId('icon-location')).toBeInTheDocument();
    expect(screen.getByTestId('icon-distance')).toBeInTheDocument();
    expect(screen.getByTestId('icon-check')).toBeInTheDocument();
    expect(screen.getByTestId('icon-percentage')).toBeInTheDocument();
  });

  test('has correct CSS classes for styling', () => {
    const { container } = render(<HotelCard hotel={mockHotel} />);
    
    // Check main container
    const card = container.firstChild;
    expect(card).toHaveClass('recommendation-card');
    
    // Check match score badge
    const matchScore = screen.getByText('92% Match');
    expect(matchScore.parentElement).toHaveStyle('background: linear-gradient(135deg, #2ecc71, #27ae60)');
  });
});