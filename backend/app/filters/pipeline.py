import logging
from typing import List, Tuple, Dict, Any

from app.models.restaurant import Restaurant
from app.models.preferences import UserPreferences
from app.data.repository import RestaurantRepository
from app.filters.location import LocationFilter
from app.filters.budget import BudgetFilter
from app.filters.cuisine import CuisineFilter
from app.filters.rating import RatingFilter
from app.filters.top_k import TopKFilter

logger = logging.getLogger(__name__)

class FilterPipeline:
    def __init__(self, stages: List[Any]):
        self.stages = stages

    def apply(self, restaurants: List[Restaurant], prefs: UserPreferences) -> List[Restaurant]:
        current_set = restaurants
        for stage in self.stages:
            current_set = stage.apply(current_set, prefs)
        return current_set

def run_pipeline_with_relaxation(
    prefs: UserPreferences, 
    repo: RestaurantRepository
) -> Tuple[List[Restaurant], Dict[str, Any]]:
    """
    Runs the filtering pipeline over the repository records.
    If strict filtering yields 0 matches, triggers a priority-ordered relaxation loop.
    Returns:
        tuple of (filtered_candidates, metadata_dict)
    """
    all_restaurants = repo.get_all()
    
    # Keep track of active parameters
    current_min_rating = prefs.min_rating
    current_allowed_tiers = [prefs.budget]
    cuisine_bypassed = False
    
    # Audit trail metadata
    meta = {
        "original_preferences": prefs.model_dump(),
        "relaxation_steps_applied": [],
        "filters_applied": ["location", "budget", "cuisine", "rating", "top_k"]
    }
    
    def run_pipeline() -> List[Restaurant]:
        pipeline = FilterPipeline([
            LocationFilter(),
            BudgetFilter(allowed_tiers=current_allowed_tiers),
            CuisineFilter(bypass=cuisine_bypassed),
            RatingFilter(min_rating_override=current_min_rating),
            TopKFilter(k=25)
        ])
        return pipeline.apply(all_restaurants, prefs)

    # 1. Strict Filtering
    candidates = run_pipeline()
    if len(candidates) > 0:
        meta["relaxed"] = False
        meta["final_rating_threshold"] = current_min_rating
        meta["final_budget_tiers"] = current_allowed_tiers
        meta["cuisine_bypassed"] = cuisine_bypassed
        return candidates, meta

    logger.info("Strict filters returned 0 candidates. Initiating filter relaxation...")
    meta["relaxation_steps_applied"].append("0_candidates_strict")

    # 2. Lower min_rating by 0.5
    if current_min_rating > 0.0:
        current_min_rating = max(0.0, current_min_rating - 0.5)
        logger.info(f"Relaxation Step 1: Lowering min_rating to {current_min_rating}")
        meta["relaxation_steps_applied"].append(f"lower_rating_to_{current_min_rating}")
        
        candidates = run_pipeline()
        if len(candidates) > 0:
            meta["relaxed"] = True
            meta["final_rating_threshold"] = current_min_rating
            meta["final_budget_tiers"] = current_allowed_tiers
            meta["cuisine_bypassed"] = cuisine_bypassed
            return candidates, meta

    # 3. Expand budget tier by one step
    if prefs.budget == "low":
        current_allowed_tiers = ["low", "medium"]
    elif prefs.budget == "medium":
        current_allowed_tiers = ["low", "medium", "high"]
    elif prefs.budget == "high":
        current_allowed_tiers = ["medium", "high"]
        
    logger.info(f"Relaxation Step 2: Expanding budget tiers to {current_allowed_tiers}")
    meta["relaxation_steps_applied"].append(f"expand_budget_to_{'_'.join(current_allowed_tiers)}")
    
    candidates = run_pipeline()
    if len(candidates) > 0:
        meta["relaxed"] = True
        meta["final_rating_threshold"] = current_min_rating
        meta["final_budget_tiers"] = current_allowed_tiers
        meta["cuisine_bypassed"] = cuisine_bypassed
        return candidates, meta

    # 4. Broaden cuisine match (bypass cuisine filter)
    cuisine_bypassed = True
    logger.info("Relaxation Step 3: Bypassing cuisine filter")
    meta["relaxation_steps_applied"].append("bypass_cuisine")
    
    candidates = run_pipeline()
    meta["relaxed"] = True
    meta["final_rating_threshold"] = current_min_rating
    meta["final_budget_tiers"] = current_allowed_tiers
    meta["cuisine_bypassed"] = cuisine_bypassed
    
    if len(candidates) == 0:
        logger.warning("Filter pipeline returned 0 matches even after full relaxation.")
        
    return candidates, meta
