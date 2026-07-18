from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from lead_bot import LeadBot

app = Flask(__name__)

# One LeadBot instance per WhatsApp number
conversations = {}

@app.route("/whatsapp", methods=["POST"])
def whatsapp_reply():
    incoming_msg = request.values.get("Body", "").strip()
    sender = request.values.get("From", "")

    if sender not in conversations:
        conversations[sender] = LeadBot()
        resp = MessagingResponse()
        resp.message(
            "👋 Welcome to SafeX Solutions! I'd love to connect you with our team.\n\n"
            "Could you tell me your *name*?"
        )
        return str(resp)

    bot = conversations[sender]
    reply_text = bot.handle_message(incoming_msg)

    resp = MessagingResponse()
    resp.message(reply_text)
    return str(resp)


if __name__ == "__main__":
    app.run(port=5000)