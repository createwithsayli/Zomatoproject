import React from 'react';
import { Sparkles } from '../Icons';

interface EmptyStateProps {
  onRelaxFilters: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ onRelaxFilters }) => {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center border-2 border-dashed border-gray-200 rounded-xl bg-white/50">
      <div className="bg-gray-100 p-4 rounded-full mb-4">
        <Sparkles className="w-8 h-8 text-gray-400" />
      </div>
      <h3 className="text-xl font-bold text-gray-800 mb-2">No matching restaurants found</h3>
      <p className="text-gray-500 max-w-md mb-6">
        We couldn't find any restaurants matching your exact preferences. Try relaxing some of your filters.
      </p>
      <button 
        onClick={onRelaxFilters}
        className="bg-white border border-gray-300 text-gray-700 font-semibold py-2 px-6 rounded-lg hover:bg-gray-50 transition-colors shadow-sm"
      >
        Clear Filters
      </button>
    </div>
  );
};
