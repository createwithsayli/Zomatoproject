from typing import List, Optional
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences

# Standard budget tier ranges
BUDGET_RANGES = {
    "low": (0, 500),
    "medium": (501, 1500),
    "high": (1501, 999999)
}

class BudgetFilter:
    def __init__(self, allowed_tiers: Optional[List[str]] = None):
        self.allowed_tiers = allowed_tiers

    def apply(self, restaurants: List[Restaurant], prefs: UserPreferences) -> List[Restaurant]:
        # Use custom/relaxed tiers if provided, otherwise default to user's selected budget
        tiers = self.allowed_tiers or [prefs.budget]
        
        filtered = []
        for r in restaurants:
            # Exclude if cost_for_two is missing (P1 edge case G-11/F-11)
            if r.cost_for_two is None:
                continue
                
            cost = r.cost_for_two
            matches = False
            for tier in tiers:
                low_bound, high_bound = BUDGET_RANGES.get(tier, (0, 999999))
                if low_bound <= cost <= high_bound:
                    matches = True
                    break
            if matches:
                filtered.append(r)
                
        return filtered
