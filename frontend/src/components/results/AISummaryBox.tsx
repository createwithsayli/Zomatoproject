import React from 'react';
import { Sparkles } from '../Icons';

interface AISummaryBoxProps {
  summary: string;
}

export const AISummaryBox: React.FC<AISummaryBoxProps> = ({ summary }) => {
  return (
    <div className="bg-white rounded-xl shadow-level-1 p-5 mb-8 border border-gray-100 flex items-start gap-4">
      <div className="bg-primary/10 p-2.5 rounded-lg flex-shrink-0">
        <Sparkles className="w-6 h-6 text-primary" />
      </div>
      <p className="text-gray-800 font-medium italic leading-relaxed pt-1">
        "{summary}"
      </p>
    </div>
  );
};
