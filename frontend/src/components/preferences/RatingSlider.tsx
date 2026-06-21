import React from 'react';

interface RatingSliderProps {
  value: number;
  onChange: (val: number) => void;
}

export const RatingSlider: React.FC<RatingSliderProps> = ({ value, onChange }) => {
  return (
    <div className="flex flex-col gap-3">
      <div className="flex justify-between items-center">
        <label className="text-sm font-semibold text-gray-700">Minimum Rating</label>
        <span className="bg-primary/10 text-primary font-bold text-xs px-2 py-1 rounded-md">
          {value.toFixed(1)}+
        </span>
      </div>
      <div className="relative w-full h-2 bg-gray-200 rounded-full">
        <div 
          className="absolute h-full bg-primary rounded-full" 
          style={{ width: `${((value - 3) / 2) * 100}%` }}
        ></div>
        <input 
          type="range" 
          min="3" 
          max="5" 
          step="0.1"
          value={value}
          onChange={(e) => onChange(parseFloat(e.target.value))}
          className="absolute top-0 w-full h-2 opacity-0 cursor-pointer"
        />
        <div 
          className="absolute top-1/2 -translate-y-1/2 w-4 h-4 bg-primary border-2 border-white rounded-full shadow-md pointer-events-none"
          style={{ left: `calc(${((value - 3) / 2) * 100}% - 8px)` }}
        ></div>
      </div>
    </div>
  );
};
