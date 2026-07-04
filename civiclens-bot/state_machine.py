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

