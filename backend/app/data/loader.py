import logging
import time
import pandas as pd
from datasets import load_dataset

logger = logging.getLogger(__name__)

def load_zomato_dataset(retries: int = 3, initial_delay: float = 2.0) -> pd.DataFrame:
    """
    Loads the Zomato restaurant recommendation dataset from Hugging Face.
    Includes retry logic with exponential backoff.
    """
    dataset_name = "ManikaSaini/zomato-restaurant-recommendation"
    delay = initial_delay
    
    for attempt in range(1, retries + 1):
        try:
            logger.info(f"Loading dataset '{dataset_name}' from Hugging Face (attempt {attempt}/{retries})...")
            dataset = load_dataset(dataset_name)
            
            if not dataset:
                raise ValueError("Loaded dataset is empty or invalid.")
                
            split = list(dataset.keys())[0]
            logger.info(f"Successfully loaded dataset. Using split: '{split}'")
            
            df = pd.DataFrame(dataset[split])
            logger.info(f"Dataset loaded. Total records: {len(df)}. Columns: {df.columns.tolist()}")
            return df
        except Exception as e:
            logger.warning(f"Attempt {attempt} failed to load dataset: {e}")
            if attempt == retries:
                logger.error("All attempts to download the dataset from Hugging Face failed.")
                raise e
            logger.info(f"Sleeping for {delay} seconds before retrying...")
            time.sleep(delay)
            delay *= 2
