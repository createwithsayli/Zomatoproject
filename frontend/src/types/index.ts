export type UserPreferences = {
  location: string;
  budget: "low" | "medium" | "high";
  cuisine: string;
  min_rating: number;
  additional?: string[];
};

export type Recommendation = {
  restaurant_name: string;
  cuisine: string;
  rating: number;
  estimated_cost: string | number;
  explanation: string;
  rank: number;
};

export type RecommendationResponse = {
  summary?: string;
  recommendations: Recommendation[];
  meta?: {
    candidates_considered?: number;
    filters_applied?: string[];
    fallback?: boolean;
  };
};
