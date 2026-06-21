import React from 'react';
import { Info } from '../Icons';

interface AlertBannerProps {
  message: string;
}

export const AlertBanner: React.FC<AlertBannerProps> = ({ message }) => {
  return (
    <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 mb-6 flex items-start gap-3 shadow-sm">
      <Info className="w-5 h-5 text-amber-500 flex-shrink-0 mt-0.5" />
      <p className="text-amber-800 text-sm font-medium">{message}</p>
    </div>
  );
};
