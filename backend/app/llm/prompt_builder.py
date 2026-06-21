import json
from typing import List, Dict, Any
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences

SYSTEM_PROMPT_TEMPLATE = """You are a restaurant recommendation assistant for an app similar to Zomato.
You will receive a user's preferences and a list of real restaurants from our database.

Your job is to:
1. Rank the top {n} restaurants that best match the user's preferences.
2. Write a brief, friendly explanation (1-2 sentences) for each pick, explaining why it matches their taste or other criteria.
3. Provide a friendly one-sentence summary of the overall selection.

Rules:
- ONLY recommend restaurants from the provided list. Never invent restaurants.
- Return valid JSON matching the specified schema.
- Consider additional preferences (e.g., family-friendly, ambient, outdoor seating, quick service, etc.) when ranking and writing explanations.
"""

USER_PROMPT_TEMPLATE = """User Preferences:
- Location: {location}
- Budget Tier: {budget}
- Cuisine: {cuisine}
- Minimum Rating: {min_rating}
- Additional: {additional_preferences}

Available Restaurants:
{json_array_of_candidates}

Return JSON matching exactly this structure:
{{
  "summary": "...",
  "recommendations": [
    {{
      "restaurant_name": "...",
      "cuisine": ["...", "..."],
      "rating": 4.2,
      "estimated_cost": "₹800 for two",
      "explanation": "...",
      "rank": 1
    }}
  ]
}}
"""

class PromptBuilder:
    @staticmethod
    def build_prompts(
        preferences: UserPreferences,
        candidates: List[Restaurant],
        limit: int = 25,
        max_recommendations: int = 5
    ) -> List[Dict[str, str]]:
        """
        Builds the system and user messages for Groq API.
        Caps candidate set at `limit`.
        """
        # Cap candidates to manage token budget
        bounded_candidates = candidates[:limit]
        
        # Serialize candidate restaurants to clean dicts
        candidates_data = []
        for r in bounded_candidates:
            candidates_data.append({
                "name": r.name,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "cost_for_two": f"₹{r.cost_for_two} for two" if r.cost_for_two else "Not available"
            })
            
        json_candidates = json.dumps(candidates_data, indent=2)
        
        # Build system prompt
        system_content = SYSTEM_PROMPT_TEMPLATE.format(n=max_recommendations)
        
        # Build user prompt
        additional_prefs_str = ", ".join(preferences.additional) if preferences.additional else "None"
        user_content = USER_PROMPT_TEMPLATE.format(
            location=preferences.location,
            budget=preferences.budget,
            cuisine=preferences.cuisine,
            min_rating=preferences.min_rating,
            additional_preferences=additional_prefs_str,
            json_array_of_candidates=json_candidates
        )
        
        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content}
        ]
