# state_machine.py
import time
import logging
from data.bills import BILLS, PERSONAS, PERSONA_LABELS
from data.votes import is_known_county as votes_is_known_county, get_constituencies, get_mp_and_votes
from data.participation import (
    is_known_county as participation_is_known_county,
    get_events_for_county,
    HOW_TO_PARTICIPATE,
    MODE_NOTES,
)
from services.document_search import search_documents
from services.deepseek import query_deepseek
from data.strings import STRINGS
from services.rule_engine import get_bill_outcome

logger = logging.getLogger(__name__)

BILL_EMAILS = {
    "health bill": "clerk.nationalassembly@parliament.go.ke",
    "the health bill 2026": "clerk.nationalassembly@parliament.go.ke",
    "finance bill": "clerk.nationalassembly@parliament.go.ke",
    "finance bill 2026": "clerk.nationalassembly@parliament.go.ke",
    "the finance bill 2026": "clerk.nationalassembly@parliament.go.ke",
    "forest conservation bill": "clerk.nationalassembly@parliament.go.ke",
    "the forest conservation and management (amendment) bill": "clerk.nationalassembly@parliament.go.ke",
    "forest conservation and management (amendment) bill": "clerk.nationalassembly@parliament.go.ke",
    "affordable housing bill": "clerk.nationalassembly@parliament.go.ke",
    "data protection (amendment) bill": "clerk.nationalassembly@parliament.go.ke",
}

MEMORANDUM_SYSTEM_PROMPT = (
    "You are Paza AI. Your task is to write a brief, professional written memorandum on behalf of a citizen "
    "addressing the Clerk of the National Assembly regarding a specific bill in Kenya.\n"
    "Draft a concise memorandum (under 200 words) using formal language. Structure it with:\n"
    "1. A header (To, From, Date, Subject)\n"
    "2. A brief, polite introduction expressing the citizen's perspective\n"
    "3. 2-3 short, clear points based directly on the feedback provided by the citizen\n"
    "4. A respectful conclusion urging the Parliament to consider the feedback.\n"
    "Keep it very direct, simple, and clean. Do not include place-holders or brackets. Use the date July 4, 2026."
)

def generate_fallback_memorandum(bill_name, user_feedback):
    return (
        f"MEMORANDUM\n\n"
        f"TO: The Clerk of the National Assembly\n"
        f"FROM: Concerned Citizen\n"
        f"DATE: July 4, 2026\n"
        f"SUBJECT: Submission of Memorandum on the {bill_name}\n\n"
        f"I am writing to submit my feedback regarding the {bill_name}.\n"
        f"Specifically, I would like to express the following concerns/suggestions:\n"
        f"- {user_feedback}\n\n"
        f"I request the committee to take these views into consideration during the public participation review.\n\n"
        f"Respectfully submitted,\n"
        f"Concerned Citizen"
    )

# ---- Session storage: one entry per WhatsApp phone number ----
SESSIONS = {}  # { phone_number: {"state": "MAIN_MENU", "data": {}, "last_accessed": float} }
SESSION_TIMEOUT_SECONDS = 15 * 60  # 15 minutes of inactivity

def cleanup_expired_sessions():
    now = time.time()
    expired = [
        u for u, s in SESSIONS.items()
        if now - s.get("last_accessed", now) > SESSION_TIMEOUT_SECONDS
    ]
    if expired:
        logger.info("Session cleanup: Pruning %d expired sessions.", len(expired))
        for u in expired:
            del SESSIONS[u]

def get_session(user):
    cleanup_expired_sessions()
    now = time.time()
    if user not in SESSIONS:
        SESSIONS[user] = {"state": "MAIN_MENU", "data": {}, "last_accessed": now}
    else:
        SESSIONS[user]["last_accessed"] = now
    return SESSIONS[user]


def _bill_list_text():
    # Plain text numbers added for screen readers
    return "\n".join(f"{i + 1}. {i + 1}️⃣ {b['title']}" for i, b in enumerate(BILLS.values()))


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
        logger.info("AUDIT - Action: MENU Reset")
        session["state"] = "MAIN_MENU"
        session["data"] = {}
        return STRINGS["MAIN_MENU"]

    state = session["state"]

    # ---------------- MAIN MENU ----------------
    if state == "MAIN_MENU":
        if lower == "1":
            logger.info("AUDIT - Action: Main Menu Selection - Target: Understand a Bill")
            session["state"] = "BILLS_CHOOSE_BILL"
            return STRINGS["CHOOSE_BILL_PROMPT"].format(bills=_bill_list_text())
        if lower == "2":
            logger.info("AUDIT - Action: Main Menu Selection - Target: Public Participation")
            session["state"] = "PARTICIPATION_CHOOSE_COUNTY"
            return STRINGS["CHOOSE_COUNTY_PROMPT"]
        if lower == "3":
            logger.info("AUDIT - Action: Main Menu Selection - Target: Know How My MP Voted")
            session["state"] = "VOTES_CHOOSE_COUNTY"
            return STRINGS["MP_COUNTY_PROMPT"]
        if lower == "4":
            logger.info("AUDIT - Action: Main Menu Selection - Target: Ask Civic AI")
            session["state"] = "ASK_CIVIC_AI"
            return STRINGS["ASK_CIVIC_AI_PROMPT"]
        if lower == "5":
            logger.info("AUDIT - Action: Main Menu Selection - Target: About & Disclosures")
            # Clear state to avoid getting stuck in about
            session["state"] = "MAIN_MENU"
            session["data"] = {}
            return STRINGS["ABOUT_MENU"]
        return STRINGS["OPTION_NOT_AVAILABLE"] + STRINGS["MAIN_MENU"]

    # ---------------- BRANCH 1: UNDERSTAND A BILL ----------------
    if state == "BILLS_CHOOSE_BILL":
        matched_key = None
        try:
            index = int(text) - 1
            if 0 <= index < len(BILLS):
                matched_key = list(BILLS.keys())[index]
        except (ValueError, TypeError):
            pass

        if not matched_key:
            matched_key = _match_bill(text)

        if not matched_key:
            logger.warning("AUDIT - Warning: Failed to resolve bill choice from input: '%s'", text[:20])
            return STRINGS["CHOOSE_BILL_INVALID"].format(bills=_bill_list_text())
        
        logger.info("AUDIT - Action: Bill Selected - Target: %s", matched_key)
        session["data"]["bill_key"] = matched_key
        session["state"] = "BILLS_CHOOSE_PERSONA"
        options = "\n".join(
            f"{i + 1}. {i + 1}️⃣ {PERSONA_LABELS[p]}" for i, p in enumerate(PERSONAS)
        )
        bill_title = BILLS[matched_key]["title"]
        return STRINGS["CHOOSE_PERSONA_PROMPT"].format(title=bill_title, options=options)

    if state == "BILLS_CHOOSE_PERSONA":
        try:
            index = int(text) - 1
            if index < 0 or index >= len(PERSONAS):
                raise ValueError
            persona = PERSONAS[index]
        except (ValueError, IndexError):
            options = "\n".join(
                f"{i + 1}. {i + 1}️⃣ {PERSONA_LABELS[p]}" for i, p in enumerate(PERSONAS)
            )
            return STRINGS["CHOOSE_PERSONA_INVALID"].format(options=options)

        bill_key = session["data"]["bill_key"]
        bill = BILLS[bill_key]
        summary = bill["summaries"][persona]

        logger.info("AUDIT - Action: Persona Summary Rendered - Bill: %s - Persona: %s", bill_key, persona)

        # Transition to deciding public participation
        session["state"] = "BILLS_DECIDE_PARTICIPATION"
        session["data"]["selected_bill"] = bill["title"]

        return STRINGS["CHOOSE_PERSONA_RESULT"].format(
            title=bill["title"],
            persona_label=PERSONA_LABELS[persona],
            summary=summary,
            status=bill.get("status", "Committee Stage")
        )

    if state == "BILLS_DECIDE_PARTICIPATION":
        if text == "1":
            bill_name = session["data"]["selected_bill"]
            logger.info("AUDIT - Action: Bill Selected for Memorandum from Understand Bill - Bill: %s", bill_name)
            session["state"] = "PARTICIPATION_MEMORANDUM_PROMPT"
            return STRINGS["PARTICIPATION_FEEDBACK_PROMPT"].format(bill=bill_name)
        elif text == "2":
            session["state"] = "MAIN_MENU"
            session["data"] = {}
            return STRINGS["MAIN_MENU"]
        else:
            return STRINGS["BILLS_DECIDE_PARTICIPATION_INVALID"]

    # ---------------- BRANCH 2: KNOW HOW MY MP VOTED ----------------
    if state == "VOTES_CHOOSE_COUNTY":
        county = text.strip()
        if not votes_is_known_county(county):
            logger.warning("AUDIT - Warning: Unknown county inputted for votes lookup: '%s'", county[:30])
            return STRINGS["MP_COUNTY_INVALID"]
        
        logger.info("AUDIT - Action: County Selected for MP Vote - Target: %s", county)
        constituencies = get_constituencies(county)
        session["data"]["county"] = county
        session["state"] = "VOTES_CHOOSE_CONSTITUENCY"
        options = "\n".join(f"{i + 1}. {i + 1}️⃣ {c}" for i, c in enumerate(constituencies))
        return STRINGS["MP_CONSTITUENCIES_PROMPT"].format(county=county.title(), options=options)

    if state == "VOTES_CHOOSE_CONSTITUENCY":
        county = session["data"]["county"]
        constituencies = get_constituencies(county)
        try:
            index = int(text) - 1
            if index < 0 or index >= len(constituencies):
                raise ValueError
            constituency = constituencies[index]
        except (ValueError, IndexError):
            options = "\n".join(f"{i + 1}. {i + 1}️⃣ {c}" for i, c in enumerate(constituencies))
            return STRINGS["MP_CONSTITUENCY_INVALID"].format(options=options)

        logger.info("AUDIT - Action: Constituency Selected for MP Vote - County: %s - Constituency: %s", county, constituency)
        record = get_mp_and_votes(county, constituency)
        mp = record["mp"]
        votes = record["votes"]

        reply = STRINGS["MP_RECORD_HEADER"].format(name=mp["name"], constituency=constituency, party=mp["party"])
        if votes:
            reply += STRINGS["MP_VOTES_HEADER"]
            for v in votes:
                reply += STRINGS["MP_VOTES_ENTRY"].format(
                    bill=v["bill"],
                    vote=v["vote"],
                    reason=v["reason"],
                    source=v["source"]
                )
        else:
            reply += STRINGS["MP_NO_VOTES"]

        session["state"] = "MAIN_MENU"
        session["data"] = {}
        return reply + STRINGS["MP_FOOTER"]

    # ---------------- BRANCH 3: PUBLIC PARTICIPATION ----------------
    if state == "PARTICIPATION_CHOOSE_COUNTY":
        county = text.strip()
        if not participation_is_known_county(county):
            logger.warning("AUDIT - Warning: Unknown county inputted for participation: '%s'", county[:30])
            return STRINGS["CHOOSE_COUNTY_INVALID"]

        logger.info("AUDIT - Action: County Selected for Participation - Target: %s", county)
        events = get_events_for_county(county)

        if events:
            reply = STRINGS["PARTICIPATION_EVENTS_HEADER"].format(county=county.title())
            for i, e in enumerate(events):
                reply += f"{i + 1}. {i + 1}️⃣ {e['bill']}: {e['date']} at {e['venue']} ({e['mode']})\n"
            
            mode_note = MODE_NOTES.get(events[0]["mode"])
            if mode_note:
                reply += f"\n💡 {mode_note}\n"
                
            reply += STRINGS["PARTICIPATION_EVENTS_PROMPT"]
            session["state"] = "PARTICIPATION_SELECT_EVENT"
            session["data"] = {
                "county": county,
                "events": events
            }
            return reply
        else:
            reply = STRINGS["PARTICIPATION_NO_EVENTS"].format(
                county=county.title(),
                instructions=HOW_TO_PARTICIPATE
            )
            session["state"] = "MAIN_MENU"
            session["data"] = {}
            return reply

    if state == "PARTICIPATION_SELECT_EVENT":
        events = session["data"].get("events", [])
        try:
            index = int(text) - 1
            if 0 <= index < len(events):
                selected_event = events[index]
            else:
                raise ValueError
        except (ValueError, TypeError):
            choices = "\n".join(f"{i + 1}. {i + 1}️⃣ {e['bill']}" for i, e in enumerate(events))
            return STRINGS["PARTICIPATION_INVALID_EVENT"].format(choices=choices)

        bill_name = selected_event["bill"]
        logger.info("AUDIT - Action: Bill Selected for Memorandum - Bill: %s", bill_name)
        session["data"]["selected_bill"] = bill_name
        session["state"] = "PARTICIPATION_MEMORANDUM_PROMPT"
        return STRINGS["PARTICIPATION_FEEDBACK_PROMPT"].format(bill=bill_name)

    if state == "PARTICIPATION_MEMORANDUM_PROMPT":
        bill_name = session["data"]["selected_bill"]
        user_feedback = text

        logger.info("AUDIT - Action: Memorandum Generation Requested - Bill: %s (length: %d chars)", bill_name, len(user_feedback))
        llm_prompt = f"Bill Name: {bill_name}\nCitizen Feedback: {user_feedback}"
        memo_text = query_deepseek(MEMORANDUM_SYSTEM_PROMPT, llm_prompt)
        
        if not memo_text:
            memo_text = generate_fallback_memorandum(bill_name, user_feedback)

        email = BILL_EMAILS.get(bill_name.lower(), "clerk@parliament.go.ke")
        
        reply = STRINGS["PARTICIPATION_MEMO_RESPONSE"].format(
            bill=bill_name,
            email=email,
            memo_text=memo_text
        )
        
        session["state"] = "MAIN_MENU"
        session["data"] = {}
        return reply

    # ---------------- BRANCH 4: ASK CIVIC AI ----------------
    if state == "ASK_CIVIC_AI":
        logger.info("AUDIT - Action: Ask Civic AI Question - Length: %d chars", len(text))
        result = search_documents(text)
        session["state"] = "MAIN_MENU"
        session["data"] = {}

        if result["source"] is None:
            return STRINGS["ASK_CIVIC_AI_RESPONSE"].format(answer=result["answer"])

        return STRINGS["ASK_CIVIC_AI_RESPONSE_WITH_SOURCE"].format(
            answer=result["answer"],
            source=result["source"],
            clause=result["clause"]
        )

    # ---------------- FALLBACK ----------------
    # Safety net: if session ever ends up in an unrecognized state, reset it.
    session["state"] = "MAIN_MENU"
    session["data"] = {}
    return STRINGS["MAIN_MENU"]


def get_bill_status_response(selected_bill: str) -> str:
    outcome_data = get_bill_outcome(selected_bill)

    if outcome_data["passed"]:
        response = (
            f"*{outcome_data['title']}* has already been *PASSED* into law.\n\n"
            f"Source: {outcome_data['source']}"
        )
    else:
        response = (
            f"*{outcome_data['title']}* has not been passed yet (Status: {outcome_data['outcome']}).\n\n"
            f"You still have an opportunity to make your voice heard!\n\n"
            f"{HOW_TO_PARTICIPATE}\n\n"
            f"Source: {outcome_data['source']}"
        )
    return response
