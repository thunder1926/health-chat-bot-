# from flask import Flask, request
# from twilio.rest import Client
# from twilio.twiml.messaging_response import MessagingResponse
# from query_rag import query_db, LANG_CODE_MAP
# from langdetect import detect
# import os

# app = Flask(__name__)

# # Twilio credentials from environment variables
# TWILIO_SID = os.environ.get("TWILIO_ACCOUNT_SID")
# TWILIO_AUTH = os.environ.get("TWILIO_AUTH_TOKEN")
# TWILIO_PHONE = os.environ.get("TWILIO_PHONE")  # Twilio number (SMS + WhatsApp)
# client = Client(TWILIO_SID, TWILIO_AUTH)


# @app.route('/message', methods=['POST'])
# def message_reply():
#     incoming_msg = request.form.get('Body')
#     sender = request.form.get('From')  # WhatsApp: whatsapp:+91xxx, SMS: +91xxx

#     print(f"DEBUG: Received message from {sender}: {incoming_msg}")

#     # Step 1: Detect language
#     try:
#         detected_code = detect(incoming_msg)
#     except Exception:
#         detected_code = "en"

#     LANG_NAME_MAP = {v: k for k, v in LANG_CODE_MAP.items()}
#     lang_name = LANG_NAME_MAP.get(detected_code, "English")
#     print(f"DEBUG: Detected language: {lang_name}")

#     # Step 2: Generate reply via RAG chatbot
#     try:
#         reply = query_db(incoming_msg, lang=lang_name)
#     except Exception as e:
#         print("Error in chatbot:", e)
#         reply = "⚠️ Sorry, I couldn't generate a reply."

#     # Step 3: Split reply if too long
#     MAX_LEN = 1500
#     if len(reply) > MAX_LEN:
#         parts = [reply[i:i+MAX_LEN] for i in range(0, len(reply), MAX_LEN)]
#     else:
#         parts = [reply]

#     # Step 4: Build Twilio MessagingResponse (WhatsApp)
#     resp = MessagingResponse()
#     if sender.startswith("whatsapp:"):
#         for part in parts:
#             resp.message(part)
#     else:
#         # If SMS sender, reply via SMS
#         for part in parts:
#             try:
#                 client.messages.create(
#                     body=part,
#                     from_=TWILIO_PHONE,
#                     to=sender
#                 )
#             except Exception as e:
#                 print("Error sending SMS:", e)
#         # Still return a minimal TwiML response to avoid errors
#         resp.message("✅ Your message was received. Reply sent via SMS.")

#     return str(resp)


# if __name__ == '__main__':
#     app.run(host="0.0.0.0", port=5050, debug=True)


from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from query_rag import query_db, LANG_CODE_MAP
from langdetect import detect

app = Flask(__name__)

@app.route('/whatsapp', methods=['POST'])
def whatsapp_reply():
    incoming_msg = request.form.get('Body')
    sender = request.form.get('From')

    print(f"DEBUG: Received message from {sender}: {incoming_msg}")

    # Detect language
    try:
        detected_code = detect(incoming_msg)
    except Exception:
        detected_code = "en"

    LANG_NAME_MAP = {v: k for k, v in LANG_CODE_MAP.items()}
    lang_name = LANG_NAME_MAP.get(detected_code, "English")
    print(f"DEBUG: Detected language: {lang_name}")

    # Get reply
    try:
        reply = query_db(incoming_msg, lang=lang_name)
    except Exception as e:
        print("Error in chatbot:", e)
        reply = "⚠️ Sorry, I couldn't generate a reply."

    # Build Twilio response with splitting if too long
    resp = MessagingResponse()
    MAX_LEN = 1500
    if len(reply) > MAX_LEN:
        parts = [reply[i:i+MAX_LEN] for i in range(0, len(reply), MAX_LEN)]
    else:
        parts = [reply]

    for part in parts:
        resp.message(part)

    return str(resp)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5050, debug=True)
