import os
import json
from supabase import create_client, Client

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

supabase: Client = None
try:
    if url and key:
        supabase = create_client(url, key)
        # Test connection
        supabase.table('patients').select("id").limit(1).execute()
except Exception as e:
    print(f"Supabase Connection Error: {e}. Switching to LOCAL JSON DB.")
    supabase = None

# --- Local JSON DB Implementation ---
DB_FILE = 'local_db.json'

def load_db():
    if not os.path.exists(DB_FILE):
        return {"patients": [], "interactions": []}
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"patients": [], "interactions": []}

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def create_patient(data):
    """
    Register a new patient.
    """
    # Clean phone number
    phone = data.get('phone', '')
    if not phone:
        return {"error": "Phone number required"}

    # Try Supabase
    if supabase:
        try:
            response = supabase.table('patients').insert(data).execute()
            return {"success": True, "data": response.data}
        except Exception as e:
            print(f"Supabase Write Failed: {e}. Fallback to Local.")
    
    # Fallback to Local JSON
    db = load_db()
    
    # Check if exists
    for p in db['patients']:
        if p.get('phone') == phone:
            return {"error": "Patient already registered (Local DB)"}
            
    db['patients'].append(data)
    save_db(db)
    return {"success": True, "data": data, "source": "local_file"}

def get_all_patients():
    """
    Retrieve all patients for the dashboard.
    """
    # Try Supabase
    if supabase:
        try:
            response = supabase.table('patients').select("*").execute()
            return response.data
        except Exception as e:
            print(f"Supabase Read All Failed: {e}")

    # Fallback
    db = load_db()
    return db.get('patients', [])

def get_patient_by_phone(phone):
    """
    Retrieve patient details by phone number.
    """
    clean_phone = phone.replace('whatsapp:', '')
    
    # Try Supabase
    if supabase:
        try:
            response = supabase.table('patients').select("*").or_(f"phone.eq.{phone},phone.eq.{clean_phone}").execute()
            if response.data:
                return response.data[0]
        except Exception as e:
            print(f"Supabase Read Failed: {e}")

    # Fallback to Local JSON
    db = load_db()
    for p in db['patients']:
        if p.get('phone') == phone or p.get('phone') == clean_phone:
            return p
    return None

def save_interaction(phone, message, response):
    """
    Log the conversation.
    """
    data = {
        "phone": phone,
        "message": message,
        "response": response
    }

    # Try Supabase
    if supabase:
        try:
            supabase.table('interactions').insert(data).execute()
            return
        except:
            pass
            
    # Fallback
    db = load_db()
    db['interactions'].append(data)
    save_db(db)

def get_recent_interactions(phone, limit=5):
    """
    Get recent chat history for context.
    """
    # Try Supabase
    if supabase:
        try:
            # Assumes table has 'created_at' or we just take the last N inserted
            response = supabase.table('interactions').select("message,response").eq('phone', phone).order('id', desc=True).limit(limit).execute()
            # Supabase returns desc, so reverse to make it chronological
            return response.data[::-1]
        except Exception as e:
            print(f"Supabase History Error: {e}")

    # Fallback to Local
    db = load_db()
    # Filter by phone
    user_chats = [i for i in db.get('interactions', []) if i.get('phone') == phone]
    return user_chats[-limit:]

