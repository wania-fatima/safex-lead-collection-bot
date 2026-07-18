"""
lead_bot.py
Core conversation logic for the SafeX Solutions WhatsApp Lead Collection Bot.
No Flask/Twilio dependency here on purpose -> can be tested locally,
imported in a Jupyter notebook, or wired to any messaging channel.
"""

import re
import os
import pandas as pd

LEADS_FILE = "leads.csv"

SERVICES = [
    "Web Development", "Cybersecurity", "Cloud Solutions",
    "AI Automation", "IT Consulting", "SEO & Marketing",
    "Social Media", "Branding & Design", "Photography",
    "Videography", "Skill Dev. Centre / Internship"
]

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
# Accepts things like +923001234567, 03001234567, 0300-1234567 (10-15 digits, optional +)
PHONE_REGEX = re.compile(r"^\+?[0-9][0-9\-\s]{8,14}[0-9]$")


def is_valid_name(text: str) -> bool:
    text = text.strip()
    if len(text) < 2 or len(text) > 50:
        return False
    # letters, spaces, dots, hyphens only (supports names like "Wania Fatima", "Dr. Ali")
    return bool(re.match(r"^[A-Za-z\s.\-]+$", text))


def is_valid_contact(text: str) -> bool:
    text = text.strip()
    return bool(EMAIL_REGEX.match(text)) or bool(PHONE_REGEX.match(text))


def save_lead(name: str, contact: str, service: str) -> None:
    new_row = pd.DataFrame([{
        "name": name,
        "contact": contact,
        "service_interest": service,
        "timestamp": pd.Timestamp.now()
    }])
    if os.path.exists(LEADS_FILE):
        new_row.to_csv(LEADS_FILE, mode="a", header=False, index=False)
    else:
        new_row.to_csv(LEADS_FILE, mode="w", header=True, index=False)


class LeadBot:
    """
    Tracks one user's conversation state and produces the next reply.
    One LeadBot instance = one conversation (keyed by phone number in app.py).
    """

    def __init__(self):
        self.stage = "ask_name"
        self.name = None
        self.contact = None
        self.service = None

    def handle_message(self, incoming_msg: str) -> str:
        incoming_msg = (incoming_msg or "").strip()

        if self.stage == "ask_name":
            return self._handle_ask_name(incoming_msg)
        elif self.stage == "ask_contact":
            return self._handle_ask_contact(incoming_msg)
        elif self.stage == "ask_service":
            return self._handle_ask_service(incoming_msg)
        else:
            return "You've already completed the lead form! Our team will be in touch soon. 😊"

    def _handle_ask_name(self, text):
        if not is_valid_name(text):
            return ("Hmm, that doesn't look like a valid name 🙏\n"
                    "Please enter your *name* using letters only (e.g. Wania Fatima).")
        self.name = text
        self.stage = "ask_contact"
        return (f"Nice to meet you, {self.name}! 📱\n\n"
                f"Could you share your *phone number or email* so our team can reach you?")

    def _handle_ask_contact(self, text):
        if not is_valid_contact(text):
            return ("That doesn't look like a valid phone number or email 🙏\n"
                    "Please enter something like *+923001234567* or *name@email.com*.")
        self.contact = text
        self.stage = "ask_service"
        service_list = "\n".join(f"{i+1}. {s}" for i, s in enumerate(SERVICES))
        return (f"Great, thanks! 🙌\n\n"
                f"Which service are you interested in? Reply with the *number*:\n\n{service_list}")

    def _handle_ask_service(self, text):
        try:
            index = int(text) - 1
            if index < 0 or index >= len(SERVICES):
                raise ValueError
        except ValueError:
            return "Please reply with a valid number from the list above 🙏"

        self.service = SERVICES[index]
        self.stage = "done"
        save_lead(self.name, self.contact, self.service)

        return (f"Thank you, {self.name}! ✅\n\n"
                f"Here's what we've got:\n"
                f"👤 Name: {self.name}\n"
                f"📞 Contact: {self.contact}\n"
                f"🛠 Interest: {self.service}\n\n"
                f"Our sales team will reach out to you shortly!")