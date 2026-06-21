import React from 'react';

export const LoadingSkeleton = () => {
  return (
    <div className="w-full flex flex-col gap-6 pt-4 animate-pulse">
      <div className="flex items-center gap-4 mb-2">
        <div className="w-8 h-8 rounded-full border-t-2 border-primary border-r-2 animate-spin"></div>
        <h3 className="text-xl font-bold text-gray-700">AI is ranking restaurants for you...</h3>
      </div>
      
      {[1, 2, 3].map((i) => (
        <div key={i} className="bg-white rounded-xl border border-gray-100 flex flex-col md:flex-row overflow-hidden shadow-sm">
          <div className="w-full md:w-56 h-48 bg-gray-200"></div>
          <div className="p-5 flex-1 flex flex-col">
            <div className="flex justify-between">
              <div className="w-48 h-6 bg-gray-200 rounded mb-3"></div>
              <div className="w-12 h-6 bg-green-100 rounded"></div>
            </div>
            <div className="w-32 h-4 bg-gray-200 rounded mb-8"></div>
            
            <div className="mt-auto h-20 bg-gray-100 rounded-lg border-l-4 border-gray-300"></div>
          </div>
        </div>
      ))}
    </div>
  );
};
