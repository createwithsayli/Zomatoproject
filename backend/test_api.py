from fastapi.testclient import TestClient
from app.main import app

def test_endpoints():
    with TestClient(app) as client:
        print("Testing /health...")
        response = client.get("/health")
        print(f"Health status code: {response.status_code}")
        print(f"Health response: {response.json()}")

        print("\nTesting GET /api/v1/meta...")
        response = client.get("/api/v1/meta")
        print(f"Meta status code: {response.status_code}")
        meta = response.json()
        print(f"Meta locations count: {len(meta.get('locations', []))}")
        print(f"Meta cuisines count: {len(meta.get('cuisines', []))}")

        print("\nTesting POST /api/v1/recommend...")
        payload = {
            "location": "Bangalore",
            "budget": "low",
            "cuisine": "Cafe",
            "min_rating": 4.0
        }
        response = client.post("/api/v1/recommend", json=payload)
        print(f"Recommend status code: {response.status_code}")
        if response.status_code == 200:
            res_json = response.json()
            print(f"Summary: {res_json.get('summary')}")
            print(f"Recommendations count: {len(res_json.get('recommendations', []))}")
        else:
            print(f"Error detail: {response.json()}")

if __name__ == "__main__":
    test_endpoints()
