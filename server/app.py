import os
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
# Serve static files from the 'Templates' folder (one level up)
app = Flask(__name__, static_folder='../Templates', static_url_path='')
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/', methods=['GET'])
def index():
    return app.send_static_file('index.html')

@app.route('/login')
def login_page():
    return app.send_static_file('login.html')

@app.route('/dashboard')
def dashboard_page():
    return app.send_static_file('dashboard.html')

@app.route('/api/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """
    Handle incoming WhatsApp messages from Twilio.
    """
    from services.whatsapp_service import handle_incoming_message
    
    incoming_msg = request.values.get('Body', '').strip()
    sender_id = request.values.get('From', '')
    
    logger.info(f"Received message from {sender_id}: {incoming_msg}")
    
    response = handle_incoming_message(sender_id, incoming_msg)
    
    return str(response)

@app.route('/api/patients', methods=['GET', 'POST'])
def handle_patients():
    from services.db_service import create_patient, get_all_patients
    
    if request.method == 'POST':
        data = request.json
        logger.info(f"Registering patient: {data}")
        result = create_patient(data)
        if result.get('error'):
            return jsonify(result), 400
        return jsonify(result), 201
        
    elif request.method == 'GET':
        # Dashboard wants list of patients
        patients = get_all_patients()
        return jsonify(patients)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
