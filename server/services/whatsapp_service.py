import os
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from services.db_service import get_patient_by_phone, save_interaction, get_recent_interactions, create_patient
from services.ai_service import generate_response

account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
twilio_client = Client(account_sid, auth_token) if account_sid and auth_token else None

def handle_incoming_message(sender_id, message_body):
    """
    Process incoming WhatsApp message.
    1. Identify patient.
    2. Getting history.
    3. Generate AI response.
    4. Send response.
    """
    # Create TwiML response container
    resp = MessagingResponse()
    
    # 1. Identify Patient
    patient = get_patient_by_phone(sender_id)
    
    # 2. Get History
    history = get_recent_interactions(sender_id)
    
    if not patient:
        # Check if they want to register
        # Format: REGISTER Name Age Condition
        if message_body.strip().upper().startswith("REGISTER"):
            parts = message_body.split()
            if len(parts) >= 4:
                try:
                    name = parts[1]
                    age = parts[2]
                    condition = " ".join(parts[3:])
                    
                    new_patient = {
                        "name": name,
                        "age": age,
                        "phone": sender_id,
                        "sickness": condition,
                        "medications": "Standard Care" 
                    }
                    create_patient(new_patient)
                    
                    ai_reply = f"✅ Registration Successful!\n\nWelcome {name}. I have noted your condition ({condition}).\nI am here to monitor your health. How are you feeling right now?"
                    
                    # Log
                    save_interaction(sender_id, message_body, ai_reply)
                    msg = resp.message()
                    msg.body(ai_reply)
                    return resp
                except Exception as e:
                    ai_reply = "Error during registration. Please try again: REGISTER Name Age Condition"
            else:
                ai_reply = "To register, please use this format:\n*REGISTER Name Age Condition*\n\nExample:\nREGISTER John 30 Malaria"
        else:
            # Guest Mode
            ai_reply = generate_response(message_body, patient_data={"name": "Guest", "sickness": "Unknown"}, history=history)
            ai_reply += "\n\n(💡 To register instantly, reply: *REGISTER Name Age Condition*)"
    else:
        # 3. Generate AI Response
        ai_reply = generate_response(message_body, patient_data=patient, history=history)
    
    # 3. Log Interaction
    save_interaction(sender_id, message_body, ai_reply)
    
    msg = resp.message()
    msg.body(ai_reply)
    
    return resp
