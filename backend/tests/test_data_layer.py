import os
import tempfile
import pandas as pd

from app.models.restaurant import Restaurant
from app.data.preprocessor import parse_rating, parse_cost, parse_cuisines, parse_location, preprocess_data
from app.data.repository import RestaurantRepository
from app.data import cache

def test_parse_rating():
    assert parse_rating("4.1/5") == 4.1
    assert parse_rating("4.1 / 5") == 4.1
    assert parse_rating("3.5") == 3.5
    assert parse_rating("NEW") is None
    assert parse_rating("-") is None
    assert parse_rating("") is None
    assert parse_rating(None) is None
    assert parse_rating("5.5") is None  # Out of range 0-5
    assert parse_rating("-1.2") is None  # Out of range 0-5

def test_parse_cost():
    assert parse_cost("800") == 800
    assert parse_cost("1,200") == 1200
    assert parse_cost("₹1,500") == 1500
    assert parse_cost("300-500") == 300
    assert parse_cost(" 300 - 500 ") == 300
    assert parse_cost("-") is None
    assert parse_cost("") is None
    assert parse_cost(None) is None

def test_parse_cuisines():
    assert parse_cuisines("Italian, Cafe, Continental") == ["Italian", "Cafe", "Continental"]
    assert parse_cuisines("North Indian") == ["North Indian"]
    assert parse_cuisines("") == []
    assert parse_cuisines(None) == []

def test_parse_location():
    assert parse_location("  banashankari  ") == "Banashankari"
    assert parse_location("bengaluru") == "Bengaluru"
    assert parse_location("") == ""
    assert parse_location(None) == ""

def test_preprocess_data():
    raw_data = {
        'name': ['Jalsa', 'Spice Elephant', None, 'New Place'],
        'rate': ['4.1/5', '3.8/5', '4.2/5', 'NEW'],  # NEW should drop, None name should drop
        'location': ['Banashankari', 'Banashankari', 'Delhi', 'Delhi'],
        'cuisines': ['North Indian, Mughlai', 'Chinese', 'Italian', 'Fast Food'],
        'approx_cost(for two people)': ['800', '1,200', '500', '100'],
        'address': ['942, 21st Main', 'Next to KIMS', 'Some Address', 'Another Address'],
        'rest_type': ['Casual Dining', 'Casual Dining', 'Cafe', 'Quick Bites']
    }
    df = pd.DataFrame(raw_data)
    cleaned_df = preprocess_data(df)
    
    # 2 rows should remain (Jalsa, Spice Elephant)
    assert len(cleaned_df) == 2
    assert list(cleaned_df['name']) == ['Jalsa', 'Spice Elephant']
    assert cleaned_df.iloc[0]['rating'] == 4.1
    assert cleaned_df.iloc[1]['cost_for_two'] == 1200
    assert cleaned_df.iloc[0]['cuisine'] == ['North Indian', 'Mughlai']

def test_cache_and_repository():
    # Setup temp file for cache path
    with tempfile.TemporaryDirectory() as tmpdir:
        test_cache_file = os.path.join(tmpdir, "test_restaurants.json")
        
        # Override cache path for testing
        original_cache_file = cache.CACHE_FILE_PATH
        original_cache_dir = cache.CACHE_DIR
        cache.CACHE_FILE_PATH = test_cache_file
        cache.CACHE_DIR = tmpdir
        
        try:
            # Create a test dataframe
            test_df = pd.DataFrame([
                {
                    'name': 'Test Cafe',
                    'location': 'Koramangala',
                    'cuisine': ['Cafe', 'Italian'],
                    'rating': 4.5,
                    'cost_for_two': 500,
                    'address': '123 Test St',
                    'rest_type': 'Cafe'
                }
            ])
            
            # Save to cache
            cache.save_to_cache(test_df)
            assert os.path.exists(test_cache_file)
            
            # Load from cache
            loaded_df = cache.load_from_cache()
            assert loaded_df is not None
            assert len(loaded_df) == 1
            assert loaded_df.iloc[0]['name'] == 'Test Cafe'
            
            # Verify Repository works with the cached data
            repo = RestaurantRepository()
            repo.load_data()
            
            assert repo.is_loaded
            assert len(repo.get_all()) == 1
            assert repo.get_all()[0].name == 'Test Cafe'
            
            # Test queries
            koramangala_rests = repo.get_by_location('Koramangala')
            assert len(koramangala_rests) == 1
            assert koramangala_rests[0].name == 'Test Cafe'
            
            # Case insensitive & trim check
            assert len(repo.get_by_location('  koramangala  ')) == 1
            assert len(repo.get_by_location('KORAMANGALA')) == 1
            assert len(repo.get_by_location('Unknown')) == 0
            
        finally:
            # Restore paths
            cache.CACHE_FILE_PATH = original_cache_file
            cache.CACHE_DIR = original_cache_dir

if __name__ == "__main__":
    print("Running unit and integration tests...")
    test_parse_rating()
    test_parse_cost()
    test_parse_cuisines()
    test_parse_location()
    test_preprocess_data()
    test_cache_and_repository()
    print("All tests passed successfully!")

