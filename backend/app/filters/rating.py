from typing import List, Optional
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences

class RatingFilter:
    def __init__(self, min_rating_override: Optional[float] = None):
        self.min_rating_override = min_rating_override

    def apply(self, restaurants: List[Restaurant], prefs: UserPreferences) -> List[Restaurant]:
        # Use custom/relaxed rating if provided, otherwise default to user's selected preference
        threshold = self.min_rating_override if self.min_rating_override is not None else prefs.min_rating
        
        if threshold <= 0.0:
            return restaurants
            
        return [r for r in restaurants if r.rating >= threshold]
