# SafeX Solutions – WhatsApp Auto-Reply Bot
## Module: Lead Collection Flow

**Author:** Wania Fatima
**Project:** SafeX Solutions Internship – Week 2 Individual Contribution
**Component:** Member 3 – Lead Collection

---

## 1. What This Module Does

This module handles the **Lead Collection Flow** for SafeX Solutions' WhatsApp Auto-Reply Bot.

When a prospect messages the bot, it holds a short, guided conversation to collect:
1. **Name**
2. **Phone number or email**
3. **Service they're interested in** (chosen from SafeX's actual service categories)

Once all three are collected, the bot confirms the details back to the user and saves the lead so it can be handed off to the sales team.

---

## 2. How It Works

The module is split into two layers, so the conversation logic can be tested and reused independently of WhatsApp:

| File | Purpose |
|---|---|
| `lead_bot.py` | Core conversation logic + input validation + saving leads to CSV. No Flask or Twilio dependency. |
| `app.py` | Flask web server that connects `lead_bot.py` to WhatsApp via Twilio's webhook. |
| `test_local.py` | Lets you chat with the bot directly in the terminal — no WhatsApp/Twilio needed. |
| `leads.csv` | Auto-generated file where every completed lead is saved (name, contact, service, timestamp). |

**Conversation flow (state machine):**

```
ask_name  →  ask_contact  →  ask_service  →  done
```

Each WhatsApp number gets its own `LeadBot` instance, so multiple people can message the bot at the same time without their conversations mixing up.

**Validation:**
- Name must be letters only (2–50 characters) — rejects things like "123" or empty input.
- Contact must match a valid email pattern or a valid phone number pattern (7–15 digits, optional `+`).
- Service selection must be a valid number from the shown list.
- Invalid input doesn't advance the conversation — the bot re-asks with a helpful hint instead.

**Service categories** were taken from the group's shared `SafeX_FAQ_Updated.xlsx` → `Category_Menu` sheet, so this module stays consistent with the rest of the team's WhatsApp bot components (e.g. the FAQ-answering module).

---

## 3. How to Run It

### Option A — Local test (no WhatsApp needed)
```bash
python test_local.py
```
Chat with the bot directly in your terminal. Type `quit` to exit. Completed leads are saved to `leads.csv`.

### Option B — Live on WhatsApp (via Twilio Sandbox)

**Requirements:** Python 3.9+, a free Twilio account with WhatsApp Sandbox activated, ngrok.

1. Install dependencies:
   ```bash
   pip install flask twilio pandas
   ```
2. Start the Flask server:
   ```bash
   python app.py
   ```
3. In a separate terminal, start ngrok to expose your local server:
   ```bash
   ngrok http 5000
   ```
4. Copy the ngrok forwarding URL (e.g. `https://xxxx.ngrok-free.dev`) and paste it into Twilio Console → **Messaging → Try it out → Send a WhatsApp message → Sandbox Settings → "When a message comes in"**, with method set to `POST`. Append `/whatsapp` to the URL (e.g. `https://xxxx.ngrok-free.dev/whatsapp`). Save.
5. From your own WhatsApp, join the Twilio sandbox by sending the sandbox's `join <code>` message once.
6. Message the sandbox number to start the conversation.

> Note: Twilio's free sandbox has a daily message limit. If replies stop working, check **Twilio Console → Monitor → Logs → Error Logs** for error `63038` (daily limit exceeded) — this resets after 24 hours. The local test mode (`test_local.py`) is unaffected by this limit and demonstrates the same underlying logic.

---

## 4. Sample Conversation

```
Bot: 👋 Welcome to SafeX Solutions! I'd love to connect you with our team.
     Could you tell me your name?
You: Wania Fatima

Bot: Nice to meet you, Wania Fatima! 📱
     Could you share your phone number or email so our team can reach you?
You: wania@example.com

Bot: Great, thanks! 🙌
     Which service are you interested in? Reply with the number:
     1. Web Development
     2. Cybersecurity
     ...
You: 4

Bot: Thank you, Wania Fatima! ✅
     Here's what we've got:
     👤 Name: Wania Fatima
     📞 Contact: wania@example.com
     🛠 Interest: AI Automation

     Our sales team will reach out to you shortly!
```

Resulting row saved to `leads.csv`:

| name | contact | service_interest | timestamp |
|---|---|---|---|
| Wania Fatima | wania@example.com | AI Automation | 2026-07-18 10:20:13 |

---

## 5. Tech Stack

- **Python 3.12**
- **Flask** – webhook server
- **Twilio API** – WhatsApp Sandbox integration
- **Pandas** – lead storage (CSV)
- **ngrok** – local tunnel for webhook testing
- **Regex** – input validation (name/email/phone)

---

## 6. Challenges & Notes

- WhatsApp messages are stateless by default — solved by tracking each sender's conversation stage in memory (`conversations` dict), keyed by their WhatsApp number.
- Twilio's free sandbox enforces a daily message cap, so a local testing mode (`test_local.py`) was built on top of the same core logic to allow unlimited testing and to keep the module demonstrable independent of any third-party quota.
- Service categories were pulled from the group's shared FAQ/category file to keep this module consistent with the rest of the bot rather than inventing a separate list.
