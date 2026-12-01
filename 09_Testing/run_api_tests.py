"""Direct API test runner using httpx.AsyncClient."""
import sys
import os
import asyncio

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, "07_Backend")
sys.path.insert(0, BACKEND_DIR)

from app.main import app
import httpx


async def run_tests():
    print("Testing with httpx.ASGITransport...")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        print("Testing /api/health...")
        r = await client.get("/api/health")
        print("Health status:", r.status_code, r.json())
        assert r.status_code == 200

        print("Testing /api/overview...")
        r = await client.get("/api/overview")
        print("Overview status:", r.status_code, "Total records:", r.json().get("total_records"))
        assert r.status_code == 200

        print("Testing /api/states...")
        r = await client.get("/api/states")
        print("States count:", len(r.json()))
        assert r.status_code == 200

        print("Testing /api/cities...")
        r = await client.get("/api/cities?state=Maharashtra")
        print("Maharashtra cities count:", len(r.json()))
        assert r.status_code == 200

        print("Testing /api/models...")
        r = await client.get("/api/models")
        print("Models count:", len(r.json()))
        assert r.status_code == 200

        print("Testing /api/predict...")
        payload = {
            "state": "Maharashtra",
            "city": "Mumbai",
            "property_type": "Apartment",
            "bedrooms": 3,
            "bathrooms": 3,
            "area_sqft": 1400,
            "furnishing": "Semi-Furnished",
            "age_years": 4
        }
        r = await client.post("/api/predict", json=payload)
        pred = r.json()
        print("Prediction status:", r.status_code, "Predicted Price:", pred.get("predicted_price"))
        assert r.status_code == 200

        print("Testing /api/affordability...")
        aff_payload = {
            "monthly_income": 120000,
            "down_payment": 1500000,
            "loan_duration_years": 20,
            "interest_rate": 8.5
        }
        r = await client.post("/api/affordability", json=aff_payload)
        aff = r.json()
        print("Affordability status:", r.status_code, "Monthly EMI:", aff.get("monthly_emi"))
        assert r.status_code == 200

        print("ALL API TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    asyncio.run(run_tests())

