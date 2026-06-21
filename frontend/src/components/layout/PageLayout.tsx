import React from 'react';

export const PageLayout = ({ sidebar, children }: { sidebar: React.ReactNode, children: React.ReactNode }) => {
  return (
    <div className="min-h-screen bg-[#fcf9f8] flex flex-col font-sans">
      <main className="flex-1 max-w-[1200px] mx-auto w-full px-6 py-8 flex flex-col md:flex-row gap-8">
        {/* Sidebar Left */}
        <aside className="w-full md:w-[320px] flex-shrink-0">
          {sidebar}
        </aside>

        {/* Main Content Right */}
        <div className="flex-1 min-w-0">
          {children}
        </div>
      </main>
      
      {/* Footer */}
      <footer className="border-t border-gray-100 py-8 bg-white mt-auto">
        <div className="max-w-[1200px] mx-auto px-6 flex flex-col items-center gap-4">
          <div className="font-bold text-gray-700 text-lg">Zomato AI Recommendations</div>
          <div className="flex items-center gap-4 text-sm text-gray-500">
            <a href="#" className="hover:text-primary transition-colors">Privacy Policy</a>
            <a href="#" className="hover:text-primary transition-colors">Terms of Service</a>
            <a href="#" className="hover:text-primary transition-colors">Cookie Policy</a>
            <a href="#" className="hover:text-primary transition-colors">Contact Us</a>
          </div>
          <div className="text-xs text-gray-400 mt-2">© 2024 Zomato AI Recommendations. Find your perfect restaurant.</div>
        </div>
      </footer>
    </div>
  );
};
