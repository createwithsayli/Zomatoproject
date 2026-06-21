from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from app.models.preferences import UserPreferences
from app.models.recommendation import RecommendationResponse
from app.orchestrator import get_orchestrator
from app.data.repository import get_repository

router = APIRouter()

@router.post("/recommend", response_model=RecommendationResponse)
def recommend(prefs: UserPreferences):
    """
    Generate restaurant recommendations based on user preferences.
    """
    try:
        orchestrator = get_orchestrator()
        return orchestrator.get_recommendations(prefs)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Wrap any unexpected error in HTTPException
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/meta")
def get_metadata() -> Dict[str, List[str]]:
    """
    Returns unique locations and popular cuisines from the dataset.
    """
    repo = get_repository()
    restaurants = repo.get_all()
    
    locations = set()
    cuisines = set()
    
    for r in restaurants:
        if r.location:
            # We stored it as Title case in the index but r.location might be anything
            locations.add(r.location.strip().title())
        for c in r.cuisine:
            if c:
                cuisines.add(c.strip().title())
                
    return {
        "locations": sorted(list(locations)),
        "cuisines": sorted(list(cuisines))
    }
