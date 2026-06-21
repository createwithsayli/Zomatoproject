import React from 'react';
import { ChevronDown } from '../Icons';

interface DropdownSelectProps {
  label: string;
  value: string;
  onChange: (val: string) => void;
  options: { label: string; value: string }[];
  icon?: React.ReactNode;
  placeholder?: string;
  error?: string;
}

export const DropdownSelect: React.FC<DropdownSelectProps> = ({ 
  label, value, onChange, options, icon, placeholder, error 
}) => {
  return (
    <div className="flex flex-col gap-2">
      <label className="text-sm font-semibold text-gray-700">{label}</label>
      <div className="relative">
        {icon && (
          <div className="absolute right-10 top-1/2 -translate-y-1/2 text-gray-500 pointer-events-none">
            {icon}
          </div>
        )}
        <select
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className={`w-full appearance-none bg-white border ${error ? 'border-primary' : 'border-gray-200'} text-gray-800 text-sm rounded-lg pl-4 pr-${icon ? '16' : '10'} py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all cursor-pointer shadow-sm`}
        >
          {placeholder && <option value="" disabled>{placeholder}</option>}
          {options.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
        <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400 pointer-events-none" />
      </div>
      {error && <span className="text-xs text-primary font-medium">{error}</span>}
    </div>
  );
};
