# app.py
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from state_machine import handle_message   # the function you built in Phase 7

app = Flask(__name__)

@app.route("/whatsapp", methods=["POST"])
def whatsapp():
    incoming_body = request.values.get("Body", "")
    from_number = request.values.get("From", "")

    reply_text = handle_message(from_number, incoming_body)

    resp = MessagingResponse()
    resp.message(reply_text)
    return str(resp)

@app.route("/", methods=["GET", "POST"])
def health():
    if request.method == "POST":
        return whatsapp()
    return "CivicLens AI is running."


if __name__ == "__main__":
    app.run(port=5000, debug=True)
