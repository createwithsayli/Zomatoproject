import React from 'react';
import { UserPreferences } from '../../types';
import { DropdownSelect } from './DropdownSelect';
import { RatingSlider } from './RatingSlider';
import { MapPin, Wallet, Utensils } from '../Icons';

interface PreferenceSidebarProps {
  preferences: UserPreferences;
  onChange: (prefs: UserPreferences) => void;
  onSubmit: () => void;
  isLoading: boolean;
}

export const PreferenceSidebar: React.FC<PreferenceSidebarProps> = ({ preferences, onChange, onSubmit, isLoading }) => {
  const updatePreference = (key: keyof UserPreferences, value: any) => {
    onChange({ ...preferences, [key]: value });
  };

  return (
    <div className="bg-white rounded-xl shadow-level-1 p-6 border border-gray-100 flex flex-col gap-6 sticky top-24">
      <h2 className="text-xl font-bold text-gray-900">Your preferences</h2>

      <DropdownSelect
        label="Location"
        value={preferences.location}
        onChange={(val) => updatePreference('location', val)}
        icon={<MapPin />}
        placeholder="Select location"
        options={[
          { label: 'Bengaluru', value: 'Bengaluru' },
          { label: 'Delhi', value: 'Delhi' },
          { label: 'Mumbai', value: 'Mumbai' },
        ]}
      />

      <DropdownSelect
        label="Budget"
        value={preferences.budget}
        onChange={(val) => updatePreference('budget', val as any)}
        icon={<Wallet />}
        placeholder="Select budget"
        error={!preferences.budget ? "Please select a budget range to continue" : undefined}
        options={[
          { label: 'Low (Up to ₹500)', value: 'low' },
          { label: 'Medium (₹501-1500)', value: 'medium' },
          { label: 'High (Above ₹1500)', value: 'high' },
        ]}
      />

      <DropdownSelect
        label="Cuisine"
        value={preferences.cuisine}
        onChange={(val) => updatePreference('cuisine', val)}
        icon={<Utensils />}
        placeholder="Any cuisine"
        options={[
          { label: 'North Indian', value: 'North Indian' },
          { label: 'South Indian', value: 'South Indian' },
          { label: 'Chinese', value: 'Chinese' },
          { label: 'Italian', value: 'Italian' },
          { label: 'Asian', value: 'Asian' },
        ]}
      />

      <RatingSlider
        value={preferences.min_rating}
        onChange={(val) => updatePreference('min_rating', val)}
      />

      <div className="flex flex-col gap-2">
        <label className="text-sm font-semibold text-gray-700">Additional Preferences</label>
        <textarea 
          placeholder="e.g. family-friendly, rooftop seating, quiet atmosphere"
          value={preferences.additional?.join(', ') || ''}
          onChange={(e) => updatePreference('additional', e.target.value.split(',').map(s => s.trim()).filter(Boolean))}
          className="w-full bg-white border border-gray-200 text-gray-800 text-sm rounded-lg p-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all resize-none h-24 shadow-sm"
        />
      </div>

      <button
        onClick={onSubmit}
        disabled={isLoading || !preferences.budget || !preferences.location}
        className="mt-2 w-full bg-primary hover:bg-primary-dark disabled:bg-primary/50 text-white font-bold py-3 px-4 rounded-lg shadow-md hover:shadow-lg transition-all active:scale-[0.98] disabled:active:scale-100 disabled:cursor-not-allowed"
      >
        {isLoading ? 'Loading...' : 'Get Recommendations'}
      </button>
    </div>
  );
};
