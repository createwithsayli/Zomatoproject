import React from 'react';
import { X } from '../Icons';

interface ActiveFiltersProps {
  filters: string[];
  onRemove: (filter: string) => void;
}

export const ActiveFilters: React.FC<ActiveFiltersProps> = ({ filters, onRemove }) => {
  if (filters.length === 0) return null;

  return (
    <div className="flex flex-wrap gap-2 mb-6">
      {filters.map((filter) => (
        <button
          key={filter}
          onClick={() => onRemove(filter)}
          className="flex items-center gap-1.5 bg-primary text-white text-xs font-semibold px-3 py-1.5 rounded-full hover:bg-primary-dark transition-colors shadow-sm"
        >
          {filter}
          <X className="w-3 h-3" />
        </button>
      ))}
    </div>
  );
};
