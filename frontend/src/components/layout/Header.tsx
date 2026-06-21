import React from 'react';
import { Search } from '../Icons';

export const Header = () => {
  return (
    <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100">
      <div className="max-w-[1200px] mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo & Nav */}
        <div className="flex items-center gap-8">
          <div className="text-primary font-bold text-xl tracking-tight">
            Zomato AI Recommendations
          </div>
          <nav className="hidden md:flex items-center gap-6">
            <a href="#" className="text-primary font-semibold border-b-2 border-primary pb-1 mt-1">Discover</a>
            <a href="#" className="text-on-surface hover:text-primary transition-colors pb-1 mt-1 font-medium">History</a>
            <a href="#" className="text-on-surface hover:text-primary transition-colors pb-1 mt-1 font-medium">Saved</a>
          </nav>
        </div>

        {/* Search & Actions */}
        <div className="flex items-center gap-4">
          <div className="relative hidden lg:block">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input 
              type="text" 
              placeholder="Search for 'Sushi'..." 
              className="pl-9 pr-4 py-2 bg-gray-50 border border-gray-200 rounded-full text-sm w-64 focus:outline-none focus:ring-1 focus:ring-primary/30 focus:border-primary/30 transition-shadow"
            />
          </div>
          <button className="text-on-surface font-semibold text-sm hover:text-primary transition-colors px-2">
            Sign In
          </button>
          <button className="bg-primary text-white px-5 py-2 rounded-lg text-sm font-semibold hover:bg-primary-dark transition-colors shadow-sm">
            Get App
          </button>
        </div>
      </div>
    </header>
  );
};
