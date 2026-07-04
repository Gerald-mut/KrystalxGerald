# eligibility checks, date/status logic
from config import TODAY
from data.bills import BILLS
from data.participation import PARTICIPATION_EVENTS, HOW_TO_PARTICIPATE, MODE_NOTES
from data.votes import COUNTIES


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
        return {"found": False}

    result = {"found": True, "title": bills["title"], "stage": bills['status']}

    return result
def get_bill_outcome(title: str) -> dict:
    bill = BILLS.get(title.lower())
    if bill is None:
        return {"passed": False, "title": title, "outcome": "Unknown"}

    status = bill.get("status", "")
    passed = status.lower() in ["passed", "assented", "act"]
    return {
        "passed": passed,
        "title": bill.get("title", title),
        "outcome": status
    }

def get_upcoming_events(county: str) -> dict:
    events = PARTICIPATION_EVENTS.get(county.lower())
    if events is None:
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
    return list(COUNTIES.get(county.lower(), {}).keys())


def get_mp_vote(county: str, constituency: str, bill_name: str) -> dict:
    county_data = COUNTIES.get(county.lower(), {})
    constituency_data = county_data.get(constituency.lower())
    if constituency_data is None:
        return {"found": False}

    mp = constituency_data["mp"]
    vote_record = next(
        (v for v in constituency_data["votes"] if v["bill"].lower() == bill_name.lower()),
        None
    )
    if vote_record is None:
        return {"found": True, "mp": mp, "vote": None}  # MP exists, no vote on this bill

    return {"found": True, "mp": mp, "vote": vote_record}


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