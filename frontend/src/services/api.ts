import type { RecommendationResponse, UserPreferences } from "../types";

const API_BASE = import.meta.env.VITE_API_URL ?? "";

export async function fetchRecommendations(
  preferences: UserPreferences,
): Promise<RecommendationResponse> {
  const response = await fetch(`${API_BASE}/api/v1/recommend`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(preferences),
  });

  if (!response.ok) {
    throw new Error(`Recommendation request failed: ${response.status}`);
  }

  return response.json();
}
