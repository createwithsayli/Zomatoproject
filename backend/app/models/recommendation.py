from pydantic import BaseModel, Field
from typing import List, Dict, Any

class Recommendation(BaseModel):
    restaurant_name: str
    cuisine: List[str]
    rating: float
    estimated_cost: str
    explanation: str
    rank: int

class RecommendationResponse(BaseModel):
    summary: str
    recommendations: List[Recommendation]
    meta: Dict[str, Any] = Field(default_factory=dict)
