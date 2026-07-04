# data/participation.py
# Schema: county-first lookup. A user provides their county and gets:
#   1) upcoming public participation events in that county
#   2) how to participate (generic steps, with a note on mode if relevant)
#
# Only these two sub-features are in scope per current design —
# "am I eligible" and "is it open" have been intentionally removed.

PARTICIPATION_EVENTS = {
    "nairobi": [
        {
            "bill": "Affordable Housing Bill",
            "date": "12 July 2026",
            "venue": "County Hall, Nairobi",
            "mode": "In-person + written memoranda",
        },
    ],
    "kiambu": [
        {
            "bill": "Finance Bill 2026",
            "date": "15 July 2026",
            "venue": "Kiambu Sub-County Office",
            "mode": "In-person",
        },
    ],
    "mombasa": [
        {
            "bill": "Data Protection (Amendment) Bill",
            "date": "20 July 2026",
            "venue": "Online (Zoom link via Parliament website)",
            "mode": "Virtual",
        },
    ],
    "kisumu": [],  # no events currently scheduled — used to test the "no events" path
}

# Generic steps, shown after a county lookup regardless of whether there's
# a live event right now — useful context either way.
HOW_TO_PARTICIPATE = (
    "How to take part in public participation:\n"
    "1. Read the bill summary first (go to 'Understand a Bill' in the main menu).\n"
    "2. Attend in person or join virtually, depending on the mode shown for the event.\n"
    "3. Prepare a short written memorandum with your view (2-3 points is enough).\n"
    "4. Submit it at the venue or via the official Parliament portal before the deadline.\n"
    "Your submission becomes part of the public record considered before the bill passes."
)

# Extra mode-specific notes, appended when relevant so the instructions feel
# tailored to the specific event a county sees rather than fully generic.
MODE_NOTES = {
    "Virtual": "Since this session is online, join a few minutes early to test your connection.",
    "In-person": "Bring a valid ID — some venues require it for entry to public participation sessions.",
    "In-person + written memoranda": (
        "You can attend in person or simply submit a written memorandum if you can't attend."
    ),
}


def get_events_for_county(county: str):
    """Returns the list of events for a county (lowercase key), or [] if none/unknown."""
    return PARTICIPATION_EVENTS.get(county.strip().lower(), [])


def is_known_county(county: str) -> bool:
    return county.strip().lower() in PARTICIPATION_EVENTS

