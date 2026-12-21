import sys
import os
from pyngrok import ngrok, conf

# Usage: python start_ngrok.py [AUTH_TOKEN]

def main():
    if len(sys.argv) > 1:
        token = sys.argv[1]
    else:
        # Read from the environment (.env) instead of hardcoding it
        from dotenv import load_dotenv
        load_dotenv()
        token = os.getenv("NGROK_AUTHTOKEN")
    
    if token:
        print(f"Setting authtoken...")
        conf.get_default().auth_token = token
    
    # Start ngrok on port 5000
    print("Starting ngrok tunnel on port 5000...")
    public_url = ngrok.connect(5000).public_url
    print(f"\nGenerared Public URL: {public_url}\n")
    print("Update your Twilio Webhook to:")
    print(f"{public_url}/api/whatsapp")
    
    # Keep alive
    try:
        # Block until CTRL-C
        ngrok_process = ngrok.get_ngrok_process()
        ngrok_process.proc.wait()
    except KeyboardInterrupt:
        print(" Shutting down ngrok...")
        ngrok.kill()

if __name__ == "__main__":
    main()
