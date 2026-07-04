# services/rule_engine.py
# eligibility checks, date/status logic
import logging
from config import TODAY
from data.bills import BILLS
from data.participation import PARTICIPATION_EVENTS, HOW_TO_PARTICIPATE, MODE_NOTES
from data.votes import COUNTIES

logger = logging.getLogger(__name__)

def check_eligibility() -> str:
    return (
        "You're eligible to participate in public participation if you are:\n"
        "- A Kenyan citizen\n"
        "- 18 years or older\n"
        "No registration is required — submissions are open to the public."
    )

def type_of_bill(title: str) -> dict:
    bills = BILLS.get(title.lower())
    if bills is None:
        logger.error("type_of_bill failed: bill '%s' not found in database.", title)
        return {"found": False}

    return {
        "found": True, 
        "title": bills["title"], 
        "stage": bills['status'],
        "source": bills.get("source", "Official Parliament Portal")
    }

def get_bill_outcome(title: str) -> dict:
    bill = BILLS.get(title.lower())
    if bill is None:
        logger.error("get_bill_outcome failed: bill '%s' not found in database.", title)
        return {
            "passed": False, 
            "title": title, 
            "outcome": "Unknown",
            "source": "Official Parliament Portal"
        }

    status = bill.get("status", "")
    passed = status.lower() in ["passed", "assented", "act"]
    return {
        "passed": passed,
        "title": bill.get("title", title),
        "outcome": status,
        "source": bill.get("source", "Official Parliament Portal")
    }

def get_upcoming_events(county: str) -> dict:
    events = PARTICIPATION_EVENTS.get(county.lower())
    if events is None:
        logger.error("get_upcoming_events failed: county '%s' not found in events database.", county)
        return {"found": False}
    if not events:
        return {"found": True, "events": []}   # valid county, just nothing scheduled
    return {"found": True, "events": events}


def get_participation_instructions(county: str = None) -> str:
    text = HOW_TO_PARTICIPATE
    if county:
        upcoming = get_upcoming_events(county)
        if upcoming.get("found") and upcoming.get("events"):
            mode = upcoming["events"][0]["mode"]
            note = MODE_NOTES.get(mode)
            if note:
                text += f"\n\nNote for this event: {note}"
    return text

def get_bill_status(title: str) -> dict:
    return type_of_bill(title)

def list_constituencies(county: str) -> list:
    county_data = COUNTIES.get(county.lower())
    if county_data is None:
        logger.error("list_constituencies failed: county '%s' not found in database.", county)
        return []
    return list(county_data.keys())

def get_mp_vote(county: str, constituency: str, bill_name: str) -> dict:
    county_data = COUNTIES.get(county.lower(), {})
    constituency_data = county_data.get(constituency.lower())
    if constituency_data is None:
        logger.error(
            "get_mp_vote failed: constituency '%s' under county '%s' not found.", 
            constituency, county
        )
        return {"found": False}

    mp = constituency_data["mp"]
    vote_record = next(
        (v for v in constituency_data["votes"] if v["bill"].lower() == bill_name.lower()),
        None
    )
    if vote_record is None:
        logger.warning(
            "get_mp_vote warning: MP '%s' in constituency '%s' has no vote record on bill '%s'.", 
            mp["name"], constituency, bill_name
        )
        return {"found": True, "mp": mp, "vote": None}  # MP exists, no vote on this bill

    return {"found": True, "mp": mp, "vote": vote_record}

def get_county_participation_details(county: str) -> dict:
    county_key = county.strip().lower()
    events = PARTICIPATION_EVENTS.get(county_key)
    if events is None:
        logger.error("get_county_participation_details failed: county '%s' not found.", county)
        return {
            "found": False,
            "events_found": False,
            "message": f"Sorry, I couldn't find any county named '{county}'."
        }

    if not events:
        instructions = get_participation_instructions()
        return {
            "found": True,
            "events_found": False,
            "message": (
                f"There are no upcoming public participation events scheduled for {county.title()} County at the moment.\n\n"
                f"{instructions}"
            )
        }

    # We have events!
    message_parts = [f"Here are the upcoming public participation events in *{county.title()} County*:\n"]

    for idx, event in enumerate(events, 1):
        bill_name = event["bill"]
        # Lookup summary of the bill
        bill_data = BILLS.get(bill_name.lower())
        summary = "No summary available."
        if bill_data:
            summary = bill_data.get("summaries", {}).get("general_citizen", "No summary available.")

        event_str = (
            f"{idx}. *{bill_name}*\n"
            f"   - *Date*: {event['date']}\n"
            f"   - *Venue*: {event['venue']}\n"
            f"   - *Mode*: {event['mode']}\n"
            f"   - *What it is about*: {summary}\n"
        )
        message_parts.append(event_str)

    # How to participate
    instructions = get_participation_instructions(county)
    message_parts.append(f"\n{instructions}")

    return {
        "found": True,
        "events_found": True,
        "message": "\n".join(message_parts)
    }




if __name__ == "__main__":
    print(check_eligibility())
    print(get_bill_status("Finance Bill 2026"))
    print(get_bill_outcome("Finance Bill 2026"))
    print(get_upcoming_events("nairobi"))
    print(get_upcoming_events("kisumu"))       # empty list, not missing
    print(get_upcoming_events("mombasa county"))  # unknown, must be found: False
    print(get_participation_instructions("mombasa"))
    print(list_constituencies("nairobi"))
    print(get_mp_vote("nairobi", "westlands", "Finance Bill 2026"))
    print(get_mp_vote("nairobi", "westlands", "Nonexistent Bill"))
    print("\n--- Testing Participation Details workflow ---")
    print(get_county_participation_details("nairobi")["message"])
    print("\n--- Testing Participation Details for County with no events ---")
    print(get_county_participation_details("kisumu")["message"])
    print("\n--- Testing Participation Details for Unknown County ---")
    print(get_county_participation_details("mombasa county")["message"])