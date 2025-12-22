Project Documentation: HealthGuard AI

Project Domain: Agentic AI Healthcare & Telemedicine
Status: Fully Implemented & Deployed
Tech Stack: Python (Flask), Llama 3 (Groq), Twilio (WhatsApp), Supabase (PostgreSQL), Vanilla JS

1. Project Overview
 Purpose
HealthGuard AI is an intelligent bridge between hospitals and patients in low-resource or remote environments. It automates patient monitoring, triage, and medication adherence using the world's most accessible interface: **WhatsApp**.
Problem Statement
In many developing regions, hospitals are overwhelmed. Patients with minor inquiries clog waiting rooms, while critical cases may be missed. Continuous monitoring of chronic patients (e.g., Malaria, Hypertension) is resource-intensive and often neglected once the patient leaves the clinic.
Objectives
1.  Automate Triage: Use AI to distinguish between routine questions and emergencies.
2.  Ensure Accessibility: Operate entirely via WhatsApp for patients, requiring no new app installation.
3.  Data Reliability: Maintain patient records robustly, functioning even with intermittent internet connectivity at the hospital.

2. System Architecture & Design
 High-Level Architecture
The system follows a **Hybrid Client-Server** model.
-  Core Backend: A Flask (Python) server acting as the central orchestrator.
-  AI Engine: Integrating Groq API (Llama 3-70b) with a **Custom Medical Knowledge Base**.
-  Communication Layer: Twilio API handling bidirectional WhatsApp messaging.
-  Data Layer: Dual-mode storage using Supabase (Cloud) for production and Local JSON (File System) for failsafe redundancy.

Data Flow
1. Registration:
    -  Method A: Hospital Staff -> Web Portal -> Flask API -> Database.
    -  Method B: Patient -> WhatsApp ("REGISTER John 30 Malaria") -> Flask -> Database.
2. Patient Interaction: Patient -> WhatsApp -> Twilio Webhook -> Flask -> AI Service.
3. AI Processing: Flask -> Database (History + Disease JSON) -> Groq API (Prompt + Context) -> Response.

---

3. How the System Works

Operational Workflow
1. Patient Registration:
    -  Hospital Mode: Staff logs into the Admin Dashboard (`/login`), enters details via UI.
    -  Self-Service Mode: Patients can simply text `REGISTER [Name] [Age] [Condition]` to the WhatsApp bot to create their own record instantly.
2. AI Monitoring & Diagnosis:
    -  Context Awareness: The system identifies the patient and retrieves their history.
    -  Symptom Analysis: The AI is fed a structured Knowledge Base (`diseases.json`). If a patient describes symptoms (e.g., "high fever and shivering"), the AI cross-references this with known patterns (e.g., Malaria) and offers guidance, while clarifying it is not a doctor.
3. Escalation:
    -   If the AI detects keywords indicating severe distress (e.g., chest pain, breathing difficulty), it overrides normal logic and triggers an Emergency Protocol.

---

4. Implementation Details

Development Approach
We adopted an Agentic Workflow approach. Instead of a simple chatbot, the system acts as an agent with "Memory" and "Tools".
- Memory: The agent queries the database for past 5 interactions to maintain conversation continuity.
- Persistence: Custom logic was written to handle "Network Flakiness".

Key Decisions
-  Why Llama 3 (via Groq)?: Chosen for its incredible inference speed (critical for real-time chat) and high reasoning capability compared to smaller models.
- Vanilla Frontend: We migrated from React to Vanilla HTML/JS to simplify the deployment stack, reducing overhead and allowing a single Flask process to serve the entire application.

Code Logic (High-Level)
```python
def handle_message(phone, text):
   patient = db.get_patient(phone)
   history = db.get_last_5_chats(phone)
   
   prompt = f"""
   You are a nurse. Patient has {patient.condition}.
   History: {history}
   User said: {text}
   Instructions: Check meds, identify emergencies.
   """
   
   return ai.generate(prompt)
```

---

5. Challenges Faced

Technical Challenges
1.  Connection Instability: During development, DNS lookups to the Cloud Database (Supabase) would frequently fail due to local network policies (`Errno 11001`).
2.  AI Amnesia: Initially, the AI treated every message as a new conversation, leading to weird loops like asking "Have you taken your meds?" five times in a row.

Constraints
-   Twilio Sandbox: We were limited to a specific sandbox number, requiring users to "join" before testing.

---

6. Solutions & Trade-offs

The "Dual-DB" Solution
To solve the connection crashes, we implemented a Failsafe Pattern.
-   The code attempts to connect to Supabase.
-   `try...except ConnectionError`: It automatically switches to a `local_db.json` file.
-   **Trade-off**: This adds code complexity but guarantees 100% uptime for the hospital staff, even if the internet cuts out.

Context Injection
To solve "AI Amnesia", we built a history retrieval function.
-   Before sending a user's message to Llama 3, we fetch the previous conversation turns.
-   We inject this into the System Prompt.
-   Result : The AI now says, "I'm glad you took your meds" instead of asking again.

---

## 7. Results & Performance

### Final Outcome
The system was successfully deployed to **Render** (Cloud Platform).
-  Responsiveness: AI replies typically generate in <1.5 seconds thanks to Groq.
-   User Experience: The Admin Dashboard provides a real-time view of registered patients with a "Premium" glassmorphic UI.

---

8. Future Improvements

1. Voice Interaction: Integrating OpenAI Whisper to allow patients to send Voice Notes (audio) instead of typing, which is crucial for elderly or illiterate patients.
2.  Doctor Alerts: Integrating Twilio SMS/Call API to physically ring a doctor's phone when the AI detects a high-confidence emergency.
3.  Data Sync: Building a background worker to sync the "Offline Local DB" with Supabase once the internet is restored.
