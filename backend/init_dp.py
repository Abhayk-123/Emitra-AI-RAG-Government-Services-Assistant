# backend/init_db.py
import sys
import os

# This line ensures Python can find the 'app' folder
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.qdrant import vector_service
import dotenv

def setup():
    print(" Starting Database Initialization...")
    dotenv.load_dotenv()
    
    try:
        vector_service.init_collection()
        print(" Success: Qdrant collection 'gov_policies' is ready.")
    except Exception as e:
        print(f" Error initializing database: {e}")

if __name__ == "__main__":
    setup()