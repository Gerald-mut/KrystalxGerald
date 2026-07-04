# data/votes.py
# Schema: county -> constituencies (list to choose from) -> MP -> voting record.
# A user first types their county, is shown the constituencies within it,
# picks one, and then sees that constituency's MP and voting record.

COUNTIES = {
    "nairobi": {
        "westlands": {
            "mp": {
                "name": "Hon. Jane Wanjiku",
                "party": "Sample Party A",
                "verified": False,
                "provenance": "Mock database record representing local MP vote records"
            },
            "votes": [
                {
                    "bill": "Finance Bill 2026",
                    "vote": "No",
                    "reason": "Opposed the Housing Levy clause",
                    "source": "Hansard, 14 May 2026",
                },
                {
                    "bill": "Affordable Housing Bill",
                    "vote": "Yes",
                    "reason": "Supported urban housing expansion",
                    "source": "Hansard, 2 June 2026",
                },
            ],
        },
        "embakasi east": {
            "mp": {
                "name": "Hon. David Mwangi",
                "party": "Sample Party C",
                "verified": False,
                "provenance": "Mock database record representing local MP vote records"
            },
            "votes": [
                {
                    "bill": "Finance Bill 2026",
                    "vote": "Yes",
                    "reason": "Supported expanded tax base for county projects",
                    "source": "Hansard, 14 May 2026",
                },
            ],
        },
    },
    "kiambu": {
        "ruiru": {
            "mp": {
                "name": "Hon. Peter Kamau",
                "party": "Sample Party B",
                "verified": False,
                "provenance": "Mock database record representing local MP vote records"
            },
            "votes": [
                {
                    "bill": "Finance Bill 2026",
                    "vote": "No",
                    "reason": "Opposed the Housing Levy clause",
                    "source": "Hansard, 14 May 2026",
                },
            ],
        },
        "kiambaa": {
            "mp": {
                "name": "Hon. Grace Njeri",
                "party": "Sample Party A",
                "verified": False,
                "provenance": "Mock database record representing local MP vote records"
            },
            "votes": [
                {
                    "bill": "Affordable Housing Bill",
                    "vote": "Yes",
                    "reason": "Supported the housing fund for her constituency",
                    "source": "Hansard, 2 June 2026",
                },
            ],
        },
    },
    "mombasa": {
        "nyali": {
            "mp": {
                "name": "Hon. Ali Said",
                "party": "Sample Party A",
                "verified": False,
                "provenance": "Mock database record representing local MP vote records"
            },
            "votes": [
                {
                    "bill": "Data Protection (Amendment) Bill",
                    "vote": "Yes",
                    "reason": "Supported stronger citizen data rights",
                    "source": "Hansard, 20 May 2026",
                },
            ],
        },
    },
    "kisumu": {
        "kisumu east": {
            "mp": {
                "name": "Hon. Achieng Otieno",
                "party": "Sample Party C",
                "verified": False,
                "provenance": "Mock database record representing local MP vote records"
            },
            "votes": [],  # used to test the "no recorded votes yet" path
        },
    },
}


def is_known_county(county: str) -> bool:
    return county.strip().lower() in COUNTIES


def get_constituencies(county: str):
    """Returns list of constituency names (title-cased) for a given county."""
    county_data = COUNTIES.get(county.strip().lower(), {})
    return [c.title() for c in county_data.keys()]


def get_mp_and_votes(county: str, constituency: str):
    """Returns {'mp': {...}, 'votes': [...]} for a county+constituency, or None if not found."""
    county_data = COUNTIES.get(county.strip().lower(), {})
    return county_data.get(constituency.strip().lower())

