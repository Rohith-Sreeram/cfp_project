from models import init_db
import os
print(f"Current Dir: {os.getcwd()}")
try:
    init_db()
    print("NEW_DATABASE_INITIALIZED_SUCCESSFULLY")
except Exception as e:
    print(f"FAILED: {e}")
