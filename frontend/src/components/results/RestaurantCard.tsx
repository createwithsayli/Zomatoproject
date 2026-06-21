import React from 'react';
import { Star, Sparkles } from '../Icons';
import { Restaurant } from '../../types';

interface RestaurantCardProps {
  restaurant: Restaurant;
}

export const RestaurantCard: React.FC<RestaurantCardProps> = ({ restaurant }) => {
  // Mock image for demonstration since the API currently doesn't return images
  const mockImageUrl = `https://source.unsplash.com/400x300/?${encodeURIComponent(restaurant.cuisine.split(',')[0])},food`;

  return (
    <div className="bg-white rounded-xl shadow-level-1 overflow-hidden border border-gray-100 flex flex-col md:flex-row mb-6 hover:shadow-level-2 transition-shadow group">
      {/* Image Area */}
      <div className="w-full md:w-56 h-48 md:h-auto flex-shrink-0 bg-gray-200 relative overflow-hidden">
        {/* Placeholder gradient for consistent looking UI without real images */}
        <div className="absolute inset-0 bg-gradient-to-br from-gray-200 to-gray-300" />
      </div>

      {/* Content Area */}
      <div className="p-5 flex-1 flex flex-col">
        <div className="flex justify-between items-start mb-2">
          <div>
            <h3 className="text-xl font-bold text-gray-900 group-hover:text-primary transition-colors flex items-center gap-3">
              {restaurant.restaurant_name}
              {restaurant.rank === 1 && (
                <span className="bg-amber-100 text-amber-700 text-[10px] font-bold px-2 py-0.5 rounded uppercase tracking-wider">Gold</span>
              )}
              {restaurant.rank === 2 && (
                <span className="bg-slate-200 text-slate-700 text-[10px] font-bold px-2 py-0.5 rounded uppercase tracking-wider">Silver</span>
              )}
              {restaurant.rank === 3 && (
                <span className="bg-orange-100 text-orange-800 text-[10px] font-bold px-2 py-0.5 rounded uppercase tracking-wider">Bronze</span>
              )}
            </h3>
            <p className="text-sm text-gray-500 mt-1">
              {restaurant.cuisine} • {restaurant.estimated_cost}
            </p>
          </div>
          
          <div className="bg-green-100 text-green-800 flex items-center gap-1 px-2 py-1 rounded-md shadow-sm">
            <span className="font-bold text-sm">{restaurant.rating.toFixed(1)}</span>
            <Star className="w-3.5 h-3.5 fill-current" />
          </div>
        </div>

        <div className="mt-auto pt-4">
          <div className="bg-gray-50/80 rounded-lg p-4 border-l-4 border-primary relative overflow-hidden">
            <div className="flex items-center gap-2 mb-1.5">
              <Sparkles className="w-4 h-4 text-primary" />
              <span className="text-primary text-xs font-bold tracking-widest uppercase">AI Insights</span>
            </div>
            <p className="text-gray-700 text-sm leading-relaxed">
              {restaurant.explanation}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
