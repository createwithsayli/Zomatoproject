import { useCallback, useState } from "react";
import { fetchRecommendations } from "../services/api";
import type { RecommendationResponse, UserPreferences } from "../types";

type Status = "idle" | "loading" | "success" | "empty" | "error";

export function useRecommendations() {
  const [status, setStatus] = useState<Status>("idle");
  const [data, setData] = useState<RecommendationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const submit = useCallback(async (preferences: UserPreferences) => {
    setStatus("loading");
    setError(null);

    try {
      const result = await fetchRecommendations(preferences);
      setData(result);
      setStatus(result.recommendations.length === 0 ? "empty" : "success");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
      setStatus("error");
    }
  }, []);

  const reset = useCallback(() => {
    setStatus("idle");
    setData(null);
    setError(null);
  }, []);

  return { status, data, error, submit, reset };
}
