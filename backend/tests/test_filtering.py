import sys
from typing import List
from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences
from app.data.repository import RestaurantRepository
from app.filters.location import LocationFilter
from app.filters.budget import BudgetFilter
from app.filters.cuisine import CuisineFilter
from app.filters.rating import RatingFilter
from app.filters.top_k import TopKFilter
from app.filters.pipeline import run_pipeline_with_relaxation

# Mock repository for testing
class MockRestaurantRepository(RestaurantRepository):
    def __init__(self, restaurants: List[Restaurant]):
        self._restaurants = restaurants
        self._location_index = {}
        for r in restaurants:
            loc = r.location.strip().title()
            if loc not in self._location_index:
                self._location_index[loc] = []
            self._location_index[loc].append(r)
        self._is_loaded = True

# Mock data
fixture_restaurants = [
    Restaurant(name="Rest A", location="Koramangala 5th Block", cuisine=["Italian", "Pizza"], rating=4.5, cost_for_two=400), # low
    Restaurant(name="Rest B", location="Indiranagar", cuisine=["North Indian", "Mughlai"], rating=4.2, cost_for_two=800),    # medium
    Restaurant(name="Rest C", location="Jp Nagar", cuisine=["Chinese"], rating=4.5, cost_for_two=1200),                      # medium
    Restaurant(name="Rest D", location="Btm", cuisine=["Cafe", "Italian"], rating=3.9, cost_for_two=None),                    # None cost
    Restaurant(name="Rest E", location="Koramangala 7th Block", cuisine=["Italian"], rating=4.5, cost_for_two=600),           # medium (midpoint 1000: dist 400)
    Restaurant(name="Rest F", location="Koramangala 5th Block", cuisine=["Italian"], rating=4.5, cost_for_two=1100),          # medium (midpoint 1000: dist 100)
    Restaurant(name="Rest G", location="Hsr", cuisine=["South Indian"], rating=4.8, cost_for_two=1800)                        # high
]

def test_location_filter():
    f = LocationFilter()
    
    # Exact
    prefs = UserPreferences(location="Indiranagar", budget="medium", cuisine="Indian", min_rating=0.0)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == 1
    assert res[0].name == "Rest B"
    
    # Substring
    prefs = UserPreferences(location="Koramangala", budget="medium", cuisine="Italian", min_rating=0.0)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == 3  # Rest A, E, F
    
    # Alias / City Level
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=0.0)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == len(fixture_restaurants)
    
    # Typo correction Levenshtein
    prefs = UserPreferences(location="Kormangala", budget="medium", cuisine="Italian", min_rating=0.0)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == 3

def test_budget_filter():
    # Low budget
    f_low = BudgetFilter()
    prefs = UserPreferences(location="Bangalore", budget="low", cuisine="Italian", min_rating=0.0)
    res = f_low.apply(fixture_restaurants, prefs)
    assert len(res) == 1
    assert res[0].name == "Rest A"
    
    # Medium budget (excludes BTM rest D because cost is None)
    f_med = BudgetFilter()
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=0.0)
    res = f_med.apply(fixture_restaurants, prefs)
    assert len(res) == 4  # Rest B, C, E, F (D is None, A is low, G is high)
    
    # Relaxed / Custom allowed tiers
    f_relaxed = BudgetFilter(allowed_tiers=["low", "medium"])
    res = f_relaxed.apply(fixture_restaurants, prefs)
    assert len(res) == 5  # Rest A, B, C, E, F

def test_cuisine_filter():
    f = CuisineFilter()
    
    # Exact match token
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=0.0)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == 4  # Rest A, D, E, F
    
    # Substring match token
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Mughlai", min_rating=0.0)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == 1
    assert res[0].name == "Rest B"
    
    # Bypassed
    f_bypass = CuisineFilter(bypass=True)
    res = f_bypass.apply(fixture_restaurants, prefs)
    assert len(res) == len(fixture_restaurants)

def test_rating_filter():
    f = RatingFilter()
    
    # Strict
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=4.5)
    res = f.apply(fixture_restaurants, prefs)
    assert len(res) == 5  # Rest A, C, E, F, G (rating >= 4.5)
    
    # Rating override
    f_override = RatingFilter(min_rating_override=4.7)
    res = f_override.apply(fixture_restaurants, prefs)
    assert len(res) == 1
    assert res[0].name == "Rest G"

def test_top_k_filter_sorting():
    # Test budget = medium (midpoint 1000)
    # Target restaurants: Rest E (rating 4.5, cost 600, dist 400), Rest F (rating 4.5, cost 1100, dist 100)
    # Expected ordering: Rest F (smaller distance from 1000) -> Rest E
    f = TopKFilter(k=2)
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=0.0)
    candidates = [r for r in fixture_restaurants if r.name in ("Rest E", "Rest F")]
    res = f.apply(candidates, prefs)
    assert len(res) == 2
    assert res[0].name == "Rest F"
    assert res[1].name == "Rest E"

def test_pipeline_relaxation():
    repo = MockRestaurantRepository(fixture_restaurants)
    
    # Strict case (no relaxation needed)
    # Bangalore + low + Italian + min 4.0
    prefs = UserPreferences(location="Bangalore", budget="low", cuisine="Italian", min_rating=4.0)
    candidates, meta = run_pipeline_with_relaxation(prefs, repo)
    assert len(candidates) == 1
    assert candidates[0].name == "Rest A"
    assert meta["relaxed"] is False
    
    # 1. Rating relaxation: Bangalore + medium + Indian + min 4.5
    # Strict yields zero because Indian (Rest B, 4.2) is below 4.5.
    # Rating relaxes to 4.0, which should find Rest B (rating 4.2).
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Mughlai", min_rating=4.5)
    candidates, meta = run_pipeline_with_relaxation(prefs, repo)
    assert len(candidates) == 1
    assert candidates[0].name == "Rest B"
    assert meta["relaxed"] is True
    assert "lower_rating_to_4.0" in meta["relaxation_steps_applied"]
    
    # 2. Budget relaxation: Bangalore + low + Chinese + min 4.5
    # Chinese (Rest C, 4.5, cost 1200) is medium budget.
    # Low budget strict yields zero. Rating relaxation doesn't help because rating 4.5 is already ok.
    # Budget expansion (low -> low/medium) should find Rest C.
    prefs = UserPreferences(location="Bangalore", budget="low", cuisine="Chinese", min_rating=4.5)
    candidates, meta = run_pipeline_with_relaxation(prefs, repo)
    assert len(candidates) == 1
    assert candidates[0].name == "Rest C"
    assert meta["relaxed"] is True
    assert "expand_budget_to_low_medium" in meta["relaxation_steps_applied"]
    
    # 3. Cuisine relaxation: Bangalore + low + French + min 4.0
    # No French cuisine at all. Full relaxation bypasses cuisine and returns Rest A (Italian, low, 4.5).
    prefs = UserPreferences(location="Bangalore", budget="low", cuisine="French", min_rating=4.0)
    candidates, meta = run_pipeline_with_relaxation(prefs, repo)
    assert len(candidates) == 5
    assert candidates[0].name == "Rest A"
    assert meta["relaxed"] is True
    assert "bypass_cuisine" in meta["relaxation_steps_applied"]

if __name__ == "__main__":
    print("Running filtering pipeline tests...")
    test_location_filter()
    test_budget_filter()
    test_cuisine_filter()
    test_rating_filter()
    test_top_k_filter_sorting()
    test_pipeline_relaxation()
    print("All filtering tests passed successfully!")
