import logging
from typing import List, Dict, Optional
import pandas as pd

from app.models.restaurant import Restaurant
from app.data.cache import load_from_cache, save_to_cache
from app.data.loader import load_zomato_dataset
from app.data.preprocessor import preprocess_data

logger = logging.getLogger(__name__)

class RestaurantRepository:
    def __init__(self):
        self._restaurants: List[Restaurant] = []
        self._location_index: Dict[str, List[Restaurant]] = {}
        self._is_loaded = False

    def load_data(self) -> None:
        """
        Loads the restaurant records. Attempts to read from local JSON cache first.
        If cache is not available, downloads the raw dataset from Hugging Face,
        preprocesses it, caches it, and loads it.
        """
        logger.info("Initializing RestaurantRepository load...")
        
        # Try local cache
        df = load_from_cache()
        
        # Cache miss or invalid -> download and preprocess
        if df is None:
            logger.info("Cache miss. Downloading raw dataset from Hugging Face...")
            raw_df = load_zomato_dataset()
            df = preprocess_data(raw_df)
            save_to_cache(df)
            
        # Populate in-memory models and indices
        restaurants = []
        location_index = {}
        
        for _, row in df.iterrows():
            try:
                # Handle potential pandas NaN issues
                cost = row.get('cost_for_two')
                if pd.isna(cost):
                    cost = None
                else:
                    cost = int(cost)
                    
                addr = row.get('address')
                if pd.isna(addr):
                    addr = None
                    
                rt = row.get('rest_type')
                if pd.isna(rt):
                    rt = None
                
                # Parse cuisines: standard load_from_cache parsing reads it as a list
                cuisine_list = row.get('cuisine')
                if isinstance(cuisine_list, str):
                    # In case it gets stored/loaded as a string representation
                    cuisine_list = [c.strip() for c in cuisine_list.strip("[]").replace("'", "").split(",") if c.strip()]
                elif not isinstance(cuisine_list, (list, tuple)):
                    cuisine_list = []
                
                restaurant = Restaurant(
                    name=str(row['name']),
                    location=str(row['location']),
                    cuisine=cuisine_list,
                    rating=float(row['rating']),
                    cost_for_two=cost,
                    address=addr,
                    rest_type=rt
                )
                restaurants.append(restaurant)
                
                # Standardize index key (trim and title-case)
                loc_key = restaurant.location.strip().title()
                if loc_key not in location_index:
                    location_index[loc_key] = []
                location_index[loc_key].append(restaurant)
            except Exception as e:
                logger.warning(f"Error parsing row in repository: {e}")
                
        self._restaurants = restaurants
        self._location_index = location_index
        self._is_loaded = True
        logger.info(f"RestaurantRepository loaded successfully. In-memory count: {len(self._restaurants)}, locations indexed: {len(self._location_index)}")

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    def get_all(self) -> List[Restaurant]:
        """
        Returns all loaded restaurant records.
        """
        return self._restaurants

    def get_by_location(self, location: str) -> List[Restaurant]:
        """
        Queries restaurants by location (case-insensitive).
        """
        loc_key = location.strip().title()
        return self._location_index.get(loc_key, [])

# Singleton instance
_repository_instance: Optional[RestaurantRepository] = None

def get_repository() -> RestaurantRepository:
    global _repository_instance
    if _repository_instance is None:
        _repository_instance = RestaurantRepository()
    return _repository_instance

