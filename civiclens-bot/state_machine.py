# state_machine.py
# Phase 7, Branches 1-2: "Understand a Bill" and "Know How My MP Voted"
# fully built and testable. Branches 3-4 (Public Participation, Ask Civic AI)
# are added the same way, one at a time, after this branch is confirmed working.

from data.bills import BILLS, PERSONAS, PERSONA_LABELS
from data.votes import is_known_county as votes_is_known_county, get_constituencies, get_mp_and_votes
from data.participation import (
    is_known_county as participation_is_known_county,
    get_events_for_county,
    HOW_TO_PARTICIPATE,
    MODE_NOTES,
)
from services.document_search import search_documents

# ---- Session storage: one entry per WhatsApp phone number ----
SESSIONS = {}  # { phone_number: {"state": "MAIN_MENU", "data": {}} }


def get_session(user):
    if user not in SESSIONS:
        SESSIONS[user] = {"state": "MAIN_MENU", "data": {}}
    return SESSIONS[user]


# ---- Main menu text ----
MAIN_MENU = (
    "👋 Welcome to CivicLens AI\n\n"
    "Choose a service:\n"
    "1️⃣ Understand a Bill\n"
    "2️⃣ Public Participation\n"
    "3️⃣ Know How My MP Voted\n"
    "4️⃣ Ask Civic AI\n\n"
    "Reply with a number (1-4). Reply MENU anytime to come back here."
)


def _bill_list_text():
    return "\n".join(f"- {b['title']}" for b in BILLS.values())


def _match_bill(user_text):
    """Loose match: user can type part of the bill title or key."""
    lowered = user_text.strip().lower()
    for key in BILLS:
        if key in lowered or lowered in key:
            return key
    return None


# ---- Main entry point: called once per incoming WhatsApp message ----
def handle_message(user, body):
    session = get_session(user)
    text = body.strip()
    lower = text.lower()

    # Global shortcut: works from anywhere, any state
    if lower in ("menu", "hi", "hello", "start"):
        session["state"] = "MAIN_MENU"
        session["data"] = {}
        return MAIN_MENU

    state = session["state"]

    # ---------------- MAIN MENU ----------------
    if state == "MAIN_MENU":
        if lower == "1":
            session["state"] = "BILLS_CHOOSE_BILL"
            return f"📄 Available bills:\n{_bill_list_text()}\n\nReply with the bill name."
        if lower == "2":
            session["state"] = "PARTICIPATION_CHOOSE_COUNTY"
            return "📍 Which county are you in? (e.g. Nairobi, Kiambu, Mombasa, Kisumu)"
        if lower == "3":
            session["state"] = "VOTES_CHOOSE_COUNTY"
            return "📍 Which county is your MP in? (e.g. Nairobi, Kiambu, Mombasa, Kisumu)"
        if lower == "4":
            session["state"] = "ASK_CIVIC_AI"
            return "💬 Go ahead, ask a question about a bill or a civic process (e.g. 'What is VAT?')."
        return "Sorry, that option isn't available yet.\n\n" + MAIN_MENU

    # ---------------- BRANCH 1: UNDERSTAND A BILL ----------------
    if state == "BILLS_CHOOSE_BILL":
        matched_key = _match_bill(text)
        if not matched_key:
            return f"Couldn't find that bill. Try one of:\n{_bill_list_text()}"
        session["data"]["bill_key"] = matched_key
        session["state"] = "BILLS_CHOOSE_PERSONA"
        options = "\n".join(
            f"{i + 1}️⃣ {PERSONA_LABELS[p]}" for i, p in enumerate(PERSONAS)
        )
        bill_title = BILLS[matched_key]["title"]
        return f"You picked: {bill_title}\n\nWho are you?\n{options}"

    if state == "BILLS_CHOOSE_PERSONA":
        try:
            index = int(text) - 1
            if index < 0:
                raise ValueError
            persona = PERSONAS[index]
        except (ValueError, IndexError):
            options = "\n".join(
                f"{i + 1}️⃣ {PERSONA_LABELS[p]}" for i, p in enumerate(PERSONAS)
            )
            return f"Please reply with a number from the list:\n{options}"

        bill = BILLS[session["data"]["bill_key"]]
        summary = bill["summaries"][persona]

        # Reset session back to the main menu now that this flow is complete
        session["state"] = "MAIN_MENU"
        session["data"] = {}

        return (
            f"📌 {bill['title']} — for {PERSONA_LABELS[persona]}s:\n{summary}\n\n"
            f"Reply MENU for more."
        )

    # ---------------- BRANCH 2: KNOW HOW MY MP VOTED ----------------
    if state == "VOTES_CHOOSE_COUNTY":
        county = text.strip()
        if not votes_is_known_county(county):
            return "Didn't recognize that county. Try: Nairobi, Kiambu, Mombasa, or Kisumu."
        constituencies = get_constituencies(county)
        session["data"]["county"] = county
        session["state"] = "VOTES_CHOOSE_CONSTITUENCY"
        options = "\n".join(f"{i + 1}️⃣ {c}" for i, c in enumerate(constituencies))
        return f"Constituencies in {county.title()}:\n{options}\n\nReply with a number."

    if state == "VOTES_CHOOSE_CONSTITUENCY":
        county = session["data"]["county"]
        constituencies = get_constituencies(county)
        try:
            index = int(text) - 1
            if index < 0:
                raise ValueError
            constituency = constituencies[index]
        except (ValueError, IndexError):
            options = "\n".join(f"{i + 1}️⃣ {c}" for i, c in enumerate(constituencies))
            return f"Please reply with a number from the list:\n{options}"

        record = get_mp_and_votes(county, constituency)
        mp = record["mp"]
        votes = record["votes"]

        reply = f"Your MP: {mp['name']} ({constituency}, {mp['party']})\n\n"
        if votes:
            reply += "🗳️ Voting record:\n"
            for v in votes:
                reply += f"- {v['bill']}: voted {v['vote']}\n  Reason: {v['reason']}\n  Source: {v['source']}\n"
        else:
            reply += "No recorded votes yet for this MP in our system."

        session["state"] = "MAIN_MENU"
        session["data"] = {}
        return reply + "\nReply MENU to go back."

    # ---------------- BRANCH 3: PUBLIC PARTICIPATION ----------------
    if state == "PARTICIPATION_CHOOSE_COUNTY":
        county = text.strip()
        if not participation_is_known_county(county):
            return "Didn't recognize that county. Try: Nairobi, Kiambu, Mombasa, or Kisumu."

        events = get_events_for_county(county)

        if events:
            reply = f"🗓️ Upcoming public participation in {county.title()}:\n"
            for e in events:
                reply += f"- {e['bill']}: {e['date']} at {e['venue']} ({e['mode']})\n"
            # Add a mode-specific tip for the first event, since that's the
            # most likely one a user in this county would actually attend.
            mode_note = MODE_NOTES.get(events[0]["mode"])
            if mode_note:
                reply += f"\n💡 {mode_note}\n"
        else:
            reply = f"No public participation events scheduled in {county.title()} right now.\n"

        reply += f"\n{HOW_TO_PARTICIPATE}"

        session["state"] = "MAIN_MENU"
        session["data"] = {}
        return reply + "\n\nReply MENU to go back."

    # ---------------- BRANCH 4: ASK CIVIC AI ----------------
    if state == "ASK_CIVIC_AI":
        result = search_documents(text)
        session["state"] = "MAIN_MENU"
        session["data"] = {}

        if result["source"] is None:
            # Out-of-scope or no-confident-match message — no source line needed.
            return result["answer"] + "\n\nReply MENU to go back."

        return (
            f"{result['answer']}\n\n"
            f"Source: {result['source']}, {result['clause']}\n\n"
            f"Reply MENU to go back."
        )

    # ---------------- FALLBACK ----------------
    # Safety net: if session ever ends up in an unrecognized state, reset it.
    session["state"] = "MAIN_MENU"
    session["data"] = {}
    return MAIN_MENU
# conversation state logic

from services.rule_engine import get_bill_outcome
from data.participation import HOW_TO_PARTICIPATE

def get_bill_status_response(selected_bill: str) -> str:
    outcome_data = get_bill_outcome(selected_bill)

    if outcome_data["passed"]:
        response = f"*{outcome_data['title']}* has already been *PASSED* into law."
    else:
        response = (
            f"*{outcome_data['title']}* has not been passed yet (Status: {outcome_data['outcome']}).\n\n"
            f"You still have an opportunity to make your voice heard!\n\n"
            f"{HOW_TO_PARTICIPATE}"
        )
    return response

