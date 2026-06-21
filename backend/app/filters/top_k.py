from typing import List
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences

# Midpoint values for budget tiers
BUDGET_MIDPOINTS = {
    "low": 250,
    "medium": 1000,
    "high": 2000
}

class TopKFilter:
    def __init__(self, k: int = 25):
        self.k = k

    def apply(self, restaurants: List[Restaurant], prefs: UserPreferences) -> List[Restaurant]:
        budget_tier = prefs.budget
        midpoint = BUDGET_MIDPOINTS.get(budget_tier, 250)
        
        def get_sort_key(r: Restaurant):
            # Primary: rating (descending) -> negative rating
            rating_key = -r.rating
            
            # Secondary: cost proximity to budget midpoint (ascending)
            cost = r.cost_for_two
            cost_dist = 99999 if cost is None else abs(cost - midpoint)
            
            # Tertiary: restaurant name (alphabetical, case-insensitive)
            name_key = r.name.lower()
            
            return (rating_key, cost_dist, name_key)
            
        sorted_rests = sorted(restaurants, key=get_sort_key)
        return sorted_rests[:self.k]
