# data/strings.py

STRINGS = {
    "MAIN_MENU": (
        "👋 Welcome to Paza AI\n\n"
        "Choose a service:\n"
        "1. 1️⃣ Understand a Bill\n"
        "2. 2️⃣ Public Participation\n"
        "3. 3️⃣ Know How My MP Voted\n"
        "4. 4️⃣ Ask Civic AI\n"
        "5. 5️⃣ About & Disclosures\n\n"
        "Reply with a number (1-5). Reply MENU anytime to come back here.\n\n"
        "🔒 Privacy Notice: We do not store your name or ID — only your county (self-reported) "
        "and session message history."
    ),
    "ABOUT_MENU": (
        "ℹ️ About Paza AI\n\n"
        "This is an unofficial civic information tool built to help citizens understand the legislative process in Kenya. "
        "It is not affiliated with the Parliament, county governments, or any government agency.\n\n"
        "📅 Data last updated: July 4, 2026 (Demo dataset).\n"
        "⚖️ Disclaimer: The AI search and memorandum generator are keyword-matching and formatting assistants. "
        "They do not constitute legal advice.\n\n"
        "Reply MENU to return to the main menu."
    ),
    "CHOOSE_BILL_PROMPT": "📄 Available bills:\n{bills}\n\nReply with a number.",
    "CHOOSE_BILL_INVALID": "Couldn't find that bill. Try replying with a number from the list:\n{bills}",
    "CHOOSE_PERSONA_PROMPT": "You picked: {title}\n\nWho are you?\n{options}",
    "CHOOSE_PERSONA_INVALID": "Please reply with a number from the list:\n{options}",
    "CHOOSE_PERSONA_RESULT": (
        "📌 {title} — for {persona_label}s:\n{summary}\n\n"
        "📈 **Status:** still in motion ({status})\n\n"
        "🗳️ **Participate:**\n"
        "You can participate in this bill's review by preparing and submitting a written memorandum.\n\n"
        "Would you like to:\n"
        "1. 1️⃣ Prepare a written memorandum for this bill now\n"
        "2. 2️⃣ Return to Main Menu\n\n"
        "Reply with a number (1 or 2)."
    ),
    "BILLS_DECIDE_PARTICIPATION_INVALID": (
        "Please reply with a number from the list:\n"
        "1. 1️⃣ Prepare a written memorandum for this bill now\n"
        "2. 2️⃣ Return to Main Menu"
    ),
    "CHOOSE_COUNTY_PROMPT": "📍 Which county are you in? (e.g. Nairobi, Kiambu, Mombasa, Kisumu)",
    "CHOOSE_COUNTY_INVALID": "Didn't recognize that county. Try: Nairobi, Kiambu, Mombasa, or Kisumu.",
    
    "MP_COUNTY_PROMPT": "📍 Which county is your MP in? (e.g. Nairobi, Kiambu, Mombasa, Kisumu)",
    "MP_COUNTY_INVALID": "Didn't recognize that county. Try: Nairobi, Kiambu, Mombasa, or Kisumu.",
    "MP_CONSTITUENCIES_PROMPT": "Constituencies in {county}:\n{options}\n\nReply with a number.",
    "MP_CONSTITUENCY_INVALID": "Please reply with a number from the list:\n{options}",
    "MP_RECORD_HEADER": "Your MP: {name} ({constituency}, {party})\n\n",
    "MP_VOTES_HEADER": "🗳️ Voting record:\n",
    "MP_VOTES_ENTRY": "- {bill}: voted {vote}\n  Reason: {reason}\n  Source: {source}\n",
    "MP_NO_VOTES": "No recorded votes yet for this MP in our system.",
    "MP_FOOTER": "\nReply MENU to go back.",
    
    "PARTICIPATION_EVENTS_HEADER": "🗓️ Upcoming public participation in {county}:\n",
    "PARTICIPATION_EVENTS_PROMPT": (
        "\nWould you like to prepare a short written memorandum for one of these bills?\n"
        "Reply with the number of the bill (e.g. 1) to generate one, or reply MENU to go back."
    ),
    "PARTICIPATION_NO_EVENTS": (
        "There are currently no public participation events scheduled in {county} County. "
        "However, you can still submit a written memorandum to Parliament at any time.\n\n"
        "{instructions}\n\n"
        "Reply MENU to go back."
    ),
    "PARTICIPATION_INVALID_EVENT": "Please reply with a valid number from the list:\n{choices}\n\nOr reply MENU to go back.",
    "PARTICIPATION_FEEDBACK_PROMPT": (
        "You selected: {bill}\n\n"
        "What is your main concern or feedback regarding this bill? "
        "Tell me in a sentence or two, and I will generate a custom memorandum for you!"
    ),
    "PARTICIPATION_MEMO_RESPONSE": (
        "📝 Here is your custom memorandum for *{bill}*:\n\n"
        "📧 **Send this email to:** `{email}`\n"
        "✉️ **Subject:** `Submission of Memorandum on the {bill}`\n\n"
        "**Copy the text below into your email body:**\n"
        "----------------------------------------\n"
        "{memo_text}\n"
        "----------------------------------------\n\n"
        "Reply MENU to go back."
    ),
    
    "ASK_CIVIC_AI_PROMPT": "💬 Go ahead, ask a question about a bill or a civic process (e.g. 'What is VAT?').",
    "ASK_CIVIC_AI_RESPONSE": "{answer}\n\nReply MENU to go back.",
    "ASK_CIVIC_AI_RESPONSE_WITH_SOURCE": "{answer}\n\nSource: {source}, {clause}\n\nReply MENU to go back.",
    
    "OUT_OF_SCOPE_MESSAGE": (
        "I'm only able to answer questions about bills and civic processes, using "
        "official documents like Finance Bills, Hansard, and Committee Reports. "
        "Try asking something like 'What is VAT?' or 'What is committee stage?'"
    ),
    "NO_CONFIDENT_MATCH_MESSAGE": (
        "I couldn't find an official source that confidently answers that. "
        "Try rephrasing, or ask about a specific bill, tax, or civic process term."
    ),
    "OPTION_NOT_AVAILABLE": "Sorry, that option isn't available yet.\n\n",
}
