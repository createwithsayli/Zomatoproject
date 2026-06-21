from pydantic import BaseModel
from typing import List, Optional

class Restaurant(BaseModel):
    name: str
    location: str
    cuisine: List[str]
    rating: float
    cost_for_two: Optional[int] = None
    address: Optional[str] = None
    rest_type: Optional[str] = None
