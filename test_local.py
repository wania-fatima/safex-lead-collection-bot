"""
test_local.py
Chat with the Lead Collection bot directly in your terminal.
No Flask, no Twilio, no WhatsApp needed - useful when Twilio's
daily sandbox limit is hit, or for quick logic testing.

Run with: python test_local.py
Type 'quit' to exit.
"""

from lead_bot import LeadBot

def main():
    bot = LeadBot()
    print("=" * 50)
    print("SafeX Lead Collection Bot - Local Test Mode")
    print("=" * 50)
    print("Bot: 👋 Welcome to SafeX Solutions! I'd love to connect you with our team.\n"
          "     Could you tell me your *name*?\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ("quit", "exit"):
            print("Bot: Ending test session. 👋")
            break

        reply = bot.handle_message(user_input)
        print(f"Bot: {reply}\n")

        if bot.stage == "done":
            print("--- Conversation complete. Lead saved to leads.csv ---")


if __name__ == "__main__":
    main()