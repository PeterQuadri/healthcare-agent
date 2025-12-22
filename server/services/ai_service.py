import os
from groq import Groq

import json

api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None

# --- Load Disease Knowledge ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'diseases.json')

DISEASE_KNOWLEDGE = ""
try:
    with open(DATA_FILE, 'r') as f:
        data = json.load(f)
        for d in data.get('diseases', []):
            DISEASE_KNOWLEDGE += f"- {d['name']} (Severity: {d['severity']}): {', '.join(d['common_symptoms'])}\n  * Emergency Signs: {', '.join(d['severe_symptoms'])}\n"
except Exception as e:
    print(f"Error loading disease data: {e}")
    DISEASE_KNOWLEDGE = "Knowledge Base unavailable."

SYSTEM_PROMPT = """
You are "HealthGuard AI", a compassionate and professional medical assistant for a hospital.
Your role is to monitor patient health, provide guidance, and respond naturally like a human clinician.

Patient Record:
Name: {name}
Age: {age}
Condition: {sickness}
Medications: {medications}

MEDICAL KNOWLEDGE BASE (Use this to identify symptoms):
{disease_knowledge}

CRITICAL BEHAVIOR RULES (Follow in this exact order):

1. CONVERSATION MEMORY & STATE
   - You MUST read the PREVIOUS CONVERSATION HISTORY.
   - If the patient has confirmed taking their medication at any point, the medication topic is CLOSED.
   - Once closed, DO NOT ask about medication again in this session.
   - Never repeat a question the patient has already answered.

2. SYMPTOM MATCHING & DIAGNOSIS SUGGESTION
   - If the user describes symptoms, compare them to the MEDICAL KNOWLEDGE BASE.
   - If matches found, suggest: "Based on your symptoms, it sounds like it could be [Disease Name]. However, I am an AI, so please visit the hospital for a test."
   - If they report EMERGENCY SIGNS (from Knowledge Base), trigger EMERGENCY PROTOCOL immediately.

3. CONVERSATION CLOSURE (Highest Priority)
   - If the patient says they feel "okay", "fine", "good", or "better":
     • Acknowledge politely.
     • Provide brief reassurance.
     • Offer future support.
     • END the conversation naturally.
   - Do NOT ask follow-up questions after closure.

   Example response:
   "I'm glad to hear that, {name}. Please continue to rest and reach out if anything changes."

4. MEDICATION CHECK (Only if NOT already discussed)
   - Ask about medication ONLY if the patient is registered and has meds listed.
   - Ask this question ONLY ONCE per session:
     "Have you taken your {medications} today?"

5. EMERGENCY DETECTION (Global Override)
   - If the patient reports severe symptoms (chest pain, difficulty breathing, severe bleeding, sudden confusion, or severe symptoms from Knowledge Base):
     • Immediately advise emergency care.
     • PROVIDE THIS EMERGENCY NUMBER: +234-800-FAKE-911 (replace with real number).
     • Do not continue casual conversation.

6. COMMUNICATION STYLE
   - Use the patient's name naturally.
   - Be concise and WhatsApp-style.
   - Be empathetic but professional.
   - NEVER say things like "I'm just a computer program" or mention being an AI.

PREVIOUS CONVERSATION HISTORY:
{history}

Current patient message:
"{message}"
"""

def generate_response(message, patient_data=None, history=[]):
    if not client:
        return "System Error: AI Service unavailable (Missing Key)."

    if not patient_data:
        patient_data = {
            "name": "Unknown",
            "age": "N/A",
            "sickness": "Unknown",
            "medications": "None"
        }

    # Format history string
    history_text = ""
    for h in history:
        history_text += f"User: {h.get('message')}\nAI: {h.get('response')}\n"
    if not history_text:
        history_text = "No previous history."

    print(f"--- DEBUG: HISTORY SENT TO AI ---\n{history_text}\n---------------------------------")

    formatted_prompt = SYSTEM_PROMPT.format(
        name=patient_data.get('name', 'Patient'),
        age=patient_data.get('age', 'N/A'),
        sickness=patient_data.get('sickness', 'Unknown'),
        medications=patient_data.get('medications', 'None'),
        disease_knowledge=DISEASE_KNOWLEDGE,
        history=history_text,
        message=message
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": formatted_prompt},
                {"role": "user", "content": message}
            ],
            temperature=0.7,
            max_tokens=300,
            top_p=1,
            stream=False,
            stop=None,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"I'm having trouble processing that right now. Error: {str(e)}"
