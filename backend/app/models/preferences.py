from pydantic import BaseModel, Field, field_validator
from typing import List, Literal

class UserPreferences(BaseModel):
    location: str
    budget: Literal["low", "medium", "high"]
    cuisine: str = Field(default="")
    min_rating: float = Field(default=0.0)
    additional: List[str] = Field(default_factory=list)

    @field_validator('location')
    @classmethod
    def non_empty_str(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace only.")
        return v.strip()

    @field_validator('min_rating')
    @classmethod
    def rating_bounds(cls, v: float) -> float:
        if not (0.0 <= v <= 5.0):
            raise ValueError("Rating must be between 0.0 and 5.0 inclusive.")
        return v
