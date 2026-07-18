import re

# Tracks each user's progress through the conversation
user_state = {}

SERVICES = [
    "Web Development", "Cybersecurity", "Cloud Solutions",
    "AI Automation", "IT Consulting", "SEO & Marketing",
    "Social Media", "Branding & Design", "Photography",
    "Videography", "Skill Dev. Centre / Internship"
]

EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
PHONE_REGEX = r"^\+?[0-9]{10,15}$"


def is_valid_name(text):
    # At least 2 characters, only letters/spaces (allows names like "Wania Fatima")
    return bool(re.match(r"^[A-Za-z\s]{2,50}$", text.strip()))


def is_valid_contact(text):
    text = text.strip()
    return bool(re.match(EMAIL_REGEX, text)) or bool(re.match(PHONE_REGEX, text.replace(" ", "").replace("-", "")))


def process_message(sender, incoming_msg):
    """
    Core conversation logic. Takes a sender ID and their message,
    returns the bot's reply as a string. Used by both the Flask
    webhook (real WhatsApp) and the local test script.
    """
    incoming_msg = incoming_msg.strip()

    if sender not in user_state:
        user_state[sender] = {"stage": "ask_name"}
        return "👋 Welcome to SafeX Solutions! I'd love to connect you with our team.\n\nCould you tell me your *name*?"

    state = user_state[sender]
    stage = state["stage"]

    if stage == "ask_name":
        if not is_valid_name(incoming_msg):
            return "That doesn't look like a valid name 🙏 Please enter your name using letters only (e.g. Wania Fatima)."
        state["name"] = incoming_msg
        state["stage"] = "ask_contact"
        return f"Nice to meet you, {incoming_msg}! 📱\n\nCould you share your *phone number or email* so our team can reach you?"

    elif stage == "ask_contact":
        if not is_valid_contact(incoming_msg):
            return "Hmm, that doesn't look like a valid phone number or email 🙏 Please try again (e.g. +923001234567 or name@email.com)."
        state["contact"] = incoming_msg
        state["stage"] = "ask_service"
        service_list = "\n".join(f"{i+1}. {s}" for i, s in enumerate(SERVICES))
        return f"Great, thanks! 🙌\n\nWhich service are you interested in? Reply with the *number*:\n\n{service_list}"

    elif stage == "ask_service":
        try:
            index = int(incoming_msg) - 1
            if index < 0:
                raise ValueError
            service = SERVICES[index]
        except (ValueError, IndexError):
            return "Please reply with a valid number from the list above 🙏"

        state["service"] = service
        state["stage"] = "done"

        from lead_storage import save_lead
        save_lead(state["name"], state["contact"], service)

        return (
            f"Thank you, {state['name']}! ✅\n\n"
            f"Here's what we've got:\n"
            f"👤 Name: {state['name']}\n"
            f"📞 Contact: {state['contact']}\n"
            f"🛠 Interest: {service}\n\n"
            f"Our sales team will reach out to you shortly!"
        )

    else:
        return "You've already completed the lead form! Our team will be in touch soon. 😊"


def reset_conversation(sender):
    """Useful for testing — clears a user's state so they can start over."""
    if sender in user_state:
        del user_state[sender]