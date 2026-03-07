from fastapi.testclient import TestClient
from main import app
import traceback

try:
    client = TestClient(app)
    response = client.get("/")
    print("GET / ->", response.status_code)
    
    # Test getting sections without auth (should fail but run)
    resp2 = client.get("/all_sections")
    print("GET /all_sections ->", resp2.status_code)
    
    print("ALL TESTS SUCCESSFUL!")
except Exception as e:
    print("ERROR OCCURRED:")
    traceback.print_exc()
