from typing import List
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences

class CuisineFilter:
    def __init__(self, bypass: bool = False):
        self.bypass = bypass

    def apply(self, restaurants: List[Restaurant], prefs: UserPreferences) -> List[Restaurant]:
        if self.bypass:
            return restaurants
            
        query = prefs.cuisine.strip().lower()
        if not query:
            return restaurants
            
        filtered = []
        for r in restaurants:
            # Match if the query matches or is a substring of any of the restaurant's cuisines
            if any(query in c.lower() for c in r.cuisine):
                filtered.append(r)
                
        return filtered
