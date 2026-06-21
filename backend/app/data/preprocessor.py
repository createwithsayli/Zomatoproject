import logging
import re
from typing import Optional, List
import pandas as pd

logger = logging.getLogger(__name__)

def parse_rating(val) -> Optional[float]:
    if pd.isna(val):
        return None
    val_str = str(val).strip()
    if val_str.upper() in ("NEW", "-", "--", ""):
        return None
    # Extract rating float number, e.g. "4.1/5" or "4.1"
    match = re.match(r'^([0-9.]+)', val_str)
    if match:
        try:
            rating = float(match.group(1))
            if 0.0 <= rating <= 5.0:
                return rating
        except ValueError:
            pass
    return None

def parse_cost(val) -> Optional[int]:
    if pd.isna(val):
        return None
    val_str = str(val).strip()
    if val_str in ("-", "--", ""):
        return None
    
    # Strip currency symbols, commas, and anything that isn't a digit or dash
    cleaned = re.sub(r'[^\d\-]', '', val_str)
    if '-' in cleaned:
        # Range format like "300-500", take lower bound
        parts = cleaned.split('-')
        val_str = parts[0].strip()
    else:
        val_str = cleaned
        
    if not val_str:
        return None
        
    try:
        return int(val_str)
    except ValueError:
        return None

def parse_cuisines(val) -> List[str]:
    if pd.isna(val):
        return []
    val_str = str(val).strip()
    if not val_str:
        return []
    return [c.strip() for c in val_str.split(',') if c.strip()]

def parse_location(val) -> str:
    if pd.isna(val):
        return ""
    return str(val).strip().title()

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean, normalize and filter raw dataset records.
    """
    logger.info("Preprocessing dataset records...")
    cleaned_rows = []
    
    has_address = 'address' in df.columns
    has_rest_type = 'rest_type' in df.columns
    
    for _, row in df.iterrows():
        name = row.get('name')
        if pd.isna(name) or not str(name).strip():
            continue
            
        rating = parse_rating(row.get('rate'))
        if rating is None:
            continue
            
        location = parse_location(row.get('location'))
        if not location:
            continue
            
        cuisine = parse_cuisines(row.get('cuisines'))
        cost_for_two = parse_cost(row.get('approx_cost(for two people)'))
        
        address = str(row['address']).strip() if (has_address and pd.notna(row['address'])) else None
        rest_type = str(row['rest_type']).strip() if (has_rest_type and pd.notna(row['rest_type'])) else None
        
        cleaned_rows.append({
            'name': str(name).strip(),
            'location': location,
            'cuisine': cuisine,
            'rating': rating,
            'cost_for_two': cost_for_two,
            'address': address,
            'rest_type': rest_type
        })
        
    cleaned_df = pd.DataFrame(cleaned_rows)
    logger.info(f"Preprocessing complete. Cleaned records: {len(cleaned_df)}")
    return cleaned_df
