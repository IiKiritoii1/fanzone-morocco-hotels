import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom/extend-expect';
import SearchForm from '../../frontend/src/components/SearchForm';

// Mock the onSubmit prop
const mockOnSubmit = jest.fn();

// Mock react-select
jest.mock('react-select', () => ({ options, value, onChange, placeholder }) => {
  const handleChange = (event) => {
    const selectedOption = options.find(
      option => option.value === event.currentTarget.value
    );
    onChange(selectedOption);
  };

  return (
    <select
      data-testid="select"
      value={value?.value || ''}
      onChange={handleChange}
    >
      <option value="">{placeholder}</option>
      {options.map(({ label, value }) => (
        <option key={value} value={value}>
          {label}
        </option>
      ))}
    </select>
  );
});

// Mock react-icons
jest.mock('react-icons/fa', () => ({
  FaSearch: () => <div data-testid="icon-search">🔍</div>,
  FaMoneyBillWave: () => <div data-testid="icon-money">💰</div>,
  FaStar: () => <div data-testid="icon-star">⭐</div>,
  FaCity: () => <div data-testid="icon-city">🏙️</div>,
  FaWifi: () => <div data-testid="icon-wifi">📶</div>,
  FaSwimmingPool: () => <div data-testid="icon-pool">🏊</div>,
  FaDumbbell: () => <div data-testid="icon-gym">💪</div>,
  FaUtensils: () => <div data-testid="icon-restaurant">🍴</div>,
  FaParking: () => <div data-testid="icon-parking">🅿️</div>,
}));

describe('SearchForm Component', () => {
  beforeEach(() => {
    mockOnSubmit.mockClear();
  });

  test('renders all form elements', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    // Check form title
    expect(screen.getByText(/Find Your Perfect Football Stay/i)).toBeInTheDocument();
    
    // Check form labels
    expect(screen.getByText(/Select City/i)).toBeInTheDocument();
    expect(screen.getByText(/Budget Level/i)).toBeInTheDocument();
    expect(screen.getByText(/Star Rating/i)).toBeInTheDocument();
    expect(screen.getByText(/Preferred Facilities/i)).toBeInTheDocument();
    
    // Check select inputs
    const selectInputs = screen.getAllByTestId('select');
    expect(selectInputs).toHaveLength(3);
    
    // Check facilities checkboxes
    expect(screen.getByText(/WiFi/i)).toBeInTheDocument();
    expect(screen.getByText(/Swimming Pool/i)).toBeInTheDocument();
    expect(screen.getByText(/Gym/i)).toBeInTheDocument();
    expect(screen.getByText(/Restaurant/i)).toBeInTheDocument();
    expect(screen.getByText(/Parking/i)).toBeInTheDocument();
    
    // Check submit button
    expect(screen.getByRole('button', { name: /Find Hotels/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Find Hotels/i })).toBeDisabled();
  });

  test('submit button is disabled when form is incomplete', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    const submitButton = screen.getByRole('button', { name: /Find Hotels/i });
    expect(submitButton).toBeDisabled();
    
    // Fill only city
    const citySelect = screen.getAllByTestId('select')[0];
    fireEvent.change(citySelect, { target: { value: 'Casablanca' } });
    expect(submitButton).toBeDisabled();
    
    // Fill city and budget
    const budgetSelect = screen.getAllByTestId('select')[1];
    fireEvent.change(budgetSelect, { target: { value: 'medium' } });
    expect(submitButton).toBeDisabled();
    
    // Fill all required fields
    const starsSelect = screen.getAllByTestId('select')[2];
    fireEvent.change(starsSelect, { target: { value: 'FourStar' } });
    expect(submitButton).toBeEnabled();
  });

  test('allows selecting facilities', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    // WiFi should not be selected initially
    const wifiLabel = screen.getByText(/WiFi/i).closest('label');
    expect(wifiLabel).not.toHaveStyle('background: #3498db');
    
    // Click WiFi
    fireEvent.click(wifiLabel);
    expect(wifiLabel).toHaveStyle('background: #3498db');
    
    // Click again to deselect
    fireEvent.click(wifiLabel);
    expect(wifiLabel).not.toHaveStyle('background: #3498db');
  });

  test('submits form with correct data', async () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    // Fill required fields
    const citySelect = screen.getAllByTestId('select')[0];
    const budgetSelect = screen.getAllByTestId('select')[1];
    const starsSelect = screen.getAllByTestId('select')[2];
    
    fireEvent.change(citySelect, { target: { value: 'Casablanca' } });
    fireEvent.change(budgetSelect, { target: { value: 'medium' } });
    fireEvent.change(starsSelect, { target: { value: 'FourStar' } });
    
    // Select facilities
    const wifiLabel = screen.getByText(/WiFi/i).closest('label');
    const poolLabel = screen.getByText(/Swimming Pool/i).closest('label');
    
    fireEvent.click(wifiLabel);
    fireEvent.click(poolLabel);
    
    // Submit form
    const submitButton = screen.getByRole('button', { name: /Find Hotels/i });
    fireEvent.click(submitButton);
    
    // Check that onSubmit was called with correct data
    await waitFor(() => {
      expect(mockOnSubmit).toHaveBeenCalledTimes(1);
      expect(mockOnSubmit).toHaveBeenCalledWith({
        city: 'Casablanca',
        budget: 'medium',
        starRating: 'FourStar',
        facilities: ['WiFi', 'Pool']
      });
    });
  });

  test('handles form submission without facilities', async () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    // Fill only required fields (no facilities)
    const citySelect = screen.getAllByTestId('select')[0];
    const budgetSelect = screen.getAllByTestId('select')[1];
    const starsSelect = screen.getAllByTestId('select')[2];
    
    fireEvent.change(citySelect, { target: { value: 'Marrakech' } });
    fireEvent.change(budgetSelect, { target: { value: 'high' } });
    fireEvent.change(starsSelect, { target: { value: 'FiveStar' } });
    
    // Submit form
    const submitButton = screen.getByRole('button', { name: /Find Hotels/i });
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockOnSubmit).toHaveBeenCalledWith({
        city: 'Marrakech',
        budget: 'high',
        starRating: 'FiveStar',
        facilities: []
      });
    });
  });

  test('displays all city options', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    const citySelect = screen.getAllByTestId('select')[0];
    const options = citySelect.querySelectorAll('option');
    
    // Should have placeholder + 6 cities
    expect(options).toHaveLength(7);
    expect(options[1].value).toBe('Casablanca');
    expect(options[2].value).toBe('Rabat');
    expect(options[3].value).toBe('Marrakech');
    expect(options[4].value).toBe('Agadir');
    expect(options[5].value).toBe('Tangier');
    expect(options[6].value).toBe('Fes');
  });

  test('displays all budget options', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    const budgetSelect = screen.getAllByTestId('select')[1];
    const options = budgetSelect.querySelectorAll('option');
    
    expect(options).toHaveLength(4); // placeholder + 3 budgets
    expect(options[1].value).toBe('low');
    expect(options[2].value).toBe('medium');
    expect(options[3].value).toBe('high');
  });

  test('displays all star rating options', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    const starsSelect = screen.getAllByTestId('select')[2];
    const options = starsSelect.querySelectorAll('option');
    
    expect(options).toHaveLength(4); // placeholder + 3 star ratings
    expect(options[1].value).toBe('ThreeStar');
    expect(options[2].value).toBe('FourStar');
    expect(options[3].value).toBe('FiveStar');
  });

  test('shows visual feedback when selecting facilities', () => {
    render(<SearchForm onSubmit={mockOnSubmit} />);
    
    // Get facility labels
    const wifiLabel = screen.getByText(/WiFi/i).closest('label');
    const poolLabel = screen.getByText(/Swimming Pool/i).closest('label');
    
    // Check initial state
    expect(wifiLabel).toHaveStyle('color: #333');
    expect(poolLabel).toHaveStyle('color: #333');
    
    // Select WiFi
    fireEvent.click(wifiLabel);
    expect(wifiLabel).toHaveStyle('color: white');
    expect(poolLabel).toHaveStyle('color: #333');
    
    // Select Pool
    fireEvent.click(poolLabel);
    expect(wifiLabel).toHaveStyle('color: white');
    expect(poolLabel).toHaveStyle('color: white');
    
    // Deselect WiFi
    fireEvent.click(wifiLabel);
    expect(wifiLabel).toHaveStyle('color: #333');
    expect(poolLabel).toHaveStyle('color: white');
  });
});