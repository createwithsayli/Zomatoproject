import json
import os

def show_first_10_entries():
    file_path = os.path.join("data", "cache", "restaurants.json")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
    
    with open(file_path, "r") as f:
        data = json.load(f)
        
    print(f"Total entries: {len(data)}")
    print("First 10 entries:\n")
    print(json.dumps(data[:10], indent=2))

if __name__ == "__main__":
    show_first_10_entries()
