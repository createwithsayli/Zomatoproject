import os
import logging
from typing import Optional
import pandas as pd

logger = logging.getLogger(__name__)

# Resolve cache directory relative to this file's path
# __file__: backend/app/data/cache.py
# parent: backend/app/data/
# grandparent: backend/app/
# great-grandparent: backend/
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(os.path.dirname(CURRENT_DIR))
WORKSPACE_DIR = os.path.dirname(BACKEND_DIR)
CACHE_DIR = os.path.join(WORKSPACE_DIR, "data", "cache")
CACHE_FILE_PATH = os.path.join(CACHE_DIR, "restaurants.json")

def get_cache_path() -> str:
    return CACHE_FILE_PATH

def save_to_cache(df: pd.DataFrame) -> None:
    """
    Saves preprocessed DataFrame to the local JSON cache.
    """
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        logger.info(f"Saving preprocessed dataset to cache: {CACHE_FILE_PATH}")
        df.to_json(CACHE_FILE_PATH, orient="records", force_ascii=False, indent=2)
        logger.info("Successfully saved dataset to cache.")
    except Exception as e:
        logger.error(f"Failed to save preprocessed dataset to cache: {e}")

def load_from_cache() -> Optional[pd.DataFrame]:
    """
    Loads preprocessed DataFrame from local JSON cache if it exists and is valid.
    """
    if not os.path.exists(CACHE_FILE_PATH):
        logger.info("No cache file found.")
        return None
        
    try:
        logger.info(f"Loading preprocessed dataset from cache: {CACHE_FILE_PATH}")
        # Check size of file to ensure it's not completely empty or corrupt
        if os.path.getsize(CACHE_FILE_PATH) == 0:
            logger.warning("Cache file is 0 bytes.")
            return None
            
        df = pd.read_json(CACHE_FILE_PATH, orient="records")
        if df.empty:
            logger.warning("Cache file is empty.")
            return None
        logger.info(f"Successfully loaded {len(df)} records from cache.")
        return df
    except Exception as e:
        logger.error(f"Failed to load dataset from cache: {e}")
        return None
