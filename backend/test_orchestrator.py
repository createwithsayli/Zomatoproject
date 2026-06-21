import asyncio
from app.models.preferences import UserPreferences
from app.orchestrator import get_orchestrator
from app.data.repository import get_repository
import json

def test():
    repo = get_repository()
    print("Loading data...")
    repo.load_data()
    
    prefs = UserPreferences(
        location="Bangalore",
        budget="medium",
        cuisine="Italian",
        min_rating=4.0
    )
    
    print("Initializing orchestrator...")
    orchestrator = get_orchestrator()
    print("Getting recommendations...")
    response = orchestrator.get_recommendations(prefs)
    
    print(response.model_dump_json(indent=2))

if __name__ == "__main__":
    test()
