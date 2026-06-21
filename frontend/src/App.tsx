import React, { useState } from 'react';
import { Header } from './components/layout/Header';
import { PageLayout } from './components/layout/PageLayout';
import { PreferenceSidebar } from './components/preferences/PreferenceSidebar';
import { ActiveFilters } from './components/results/ActiveFilters';
import { AlertBanner } from './components/results/AlertBanner';
import { AISummaryBox } from './components/results/AISummaryBox';
import { RestaurantCard } from './components/results/RestaurantCard';
import { LoadingSkeleton } from './components/results/LoadingSkeleton';
import { EmptyState } from './components/results/EmptyState';
import { UserPreferences, RecommendationResponse } from './types';

function App() {
  const [preferences, setPreferences] = useState<UserPreferences>({
    location: 'Bengaluru',
    budget: 'medium',
    cuisine: '',
    min_rating: 4.0,
    additional: [],
  });

  const [isLoading, setIsLoading] = useState(false);
  const [response, setResponse] = useState<RecommendationResponse | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async () => {
    setIsLoading(true);
    setHasSearched(true);
    setError(null);
    setResponse(null);

    try {
      const res = await fetch('http://localhost:8000/api/v1/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: preferences.location,
          budget: preferences.budget,
          cuisine: preferences.cuisine || undefined,
          min_rating: preferences.min_rating,
          additional: preferences.additional.length > 0 ? preferences.additional : undefined,
        }),
      });

      if (!res.ok) {
        if (res.status === 404) {
          // No results found
          setResponse({ recommendations: [] });
          setIsLoading(false);
          return;
        }
        throw new Error('Failed to fetch recommendations');
      }

      const data = await res.json();
      setResponse(data);
    } catch (err) {
      console.error(err);
      setError('An error occurred while fetching recommendations. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const activeFiltersList = [
    preferences.location,
    preferences.budget ? `${preferences.budget.charAt(0).toUpperCase() + preferences.budget.slice(1)}` : '',
    preferences.cuisine,
    preferences.min_rating > 3 ? `${preferences.min_rating.toFixed(1)}+` : '',
  ].filter(Boolean);

  const handleRemoveFilter = (filter: string) => {
    if (filter === preferences.location) setPreferences(p => ({ ...p, location: '' }));
    if (filter.toLowerCase() === preferences.budget) setPreferences(p => ({ ...p, budget: '' }));
    if (filter === preferences.cuisine) setPreferences(p => ({ ...p, cuisine: '' }));
    if (filter === `${preferences.min_rating.toFixed(1)}+`) setPreferences(p => ({ ...p, min_rating: 3.0 }));
  };

  const handleRelaxFilters = () => {
    setPreferences(p => ({ ...p, min_rating: 3.0, cuisine: '' }));
    setResponse(null);
    setHasSearched(false);
  };

  return (
    <div className="min-h-screen bg-surface">
      <Header />
      
      <PageLayout
        sidebar={
          <PreferenceSidebar 
            preferences={preferences} 
            onChange={setPreferences} 
            onSubmit={handleSearch}
            isLoading={isLoading}
          />
        }
      >
        <div className="flex flex-col h-full">
          {hasSearched && !isLoading && <ActiveFilters filters={activeFiltersList} onRemove={handleRemoveFilter} />}
          
          {error && <AlertBanner message={error} />}

          {!hasSearched && !isLoading && (
            <div className="flex-1 flex items-center justify-center border-2 border-dashed border-gray-200 rounded-xl bg-white/50 min-h-[400px]">
              <div className="text-center">
                <h3 className="text-xl font-bold text-gray-800 mb-2">Ready to discover?</h3>
                <p className="text-gray-500">Select your preferences and get AI-curated restaurant recommendations.</p>
              </div>
            </div>
          )}

          {isLoading && <LoadingSkeleton />}

          {response && !isLoading && response.recommendations.length === 0 && (
            <EmptyState onRelaxFilters={handleRelaxFilters} />
          )}

          {response && !isLoading && response.recommendations.length > 0 && (
            <>
              {response.meta?.fallback && (
                <AlertBanner message="AI ranking is currently unavailable. Showing top rated spots instead." />
              )}
              {response.summary && <AISummaryBox summary={response.summary} />}
              
              <div className="flex flex-col gap-0">
                {response.recommendations.map((restaurant, idx) => (
                  <RestaurantCard key={idx} restaurant={restaurant} />
                ))}
              </div>
            </>
          )}
        </div>
      </PageLayout>
    </div>
  );
}

export default App;
