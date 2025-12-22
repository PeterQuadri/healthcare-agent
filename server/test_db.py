import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

print(f"URL: {url}")
print(f"Key Reference: {key[:10]}...") 

if not url or not key:
    print("Error: Missing credentials")
    exit(1)

try:
    print("Attempting to connect...")
    supabase: Client = create_client(url, key)
    print("Client created. Attempting request...")
    
    # Try a simple select. Even if table is empty it should work.
    # If table doesn't exist it will error effectively.
    response = supabase.table('patients').select("*").limit(1).execute()
    
    print("Connection Successful!")
    print(f"Data: {response.data}")
except Exception as e:
    print(f"\nCONNECTION FAILED: {type(e).__name__}")
    print(f"Error details: {e}")
