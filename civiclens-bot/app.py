# app.py
import logging
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from state_machine import handle_message
from services.privacy import mask_phone

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route("/whatsapp", methods=["POST"])
def whatsapp():
    incoming_body = request.values.get("Body", "")
    from_number = request.values.get("From", "")

    # Mask phone number before logging
    masked_from = mask_phone(from_number)
    logger.info("Received message from %s (length: %d chars)", masked_from, len(incoming_body))

    reply_text = handle_message(from_number, incoming_body)

    resp = MessagingResponse()
    resp.message(reply_text)
    return str(resp), 200, {"Content-Type": "text/xml"}

@app.route("/", methods=["GET", "POST"])
def health():
    if request.method == "POST":
        return whatsapp()
    return "CivicLens AI is running."


if __name__ == "__main__":
    app.run(port=5000, debug=True)

