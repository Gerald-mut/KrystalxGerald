# Paza
Built during the Democracy & AI Hackathon — July 4th, 2026 Hosted by Mozilla Foundation & KamiLimu

## Team
| Name | Role | GitHub |
| --- | --- | --- |
| Krystal Akinyi | Software Developer and Cybersecurity Specialist | @Krease-c |
| Gerald Muteru | Sotware Developer | @Gerald-mut |

**Team Name:** [T022 
**University:** Meru University of Science and Technology

## Problem & User
### Problem Statement
Young Kenyan taxpayers, university students, informal workers, and digitally active citizens face growing distrust in government taxation and public finance decision-making, as seen during the Finance Bill 2024 and Finance Bill 2026 protests. This distrust intensified after the July 2024 Court of Appeal ruling that declared the Finance Act 2023 unconstitutional because Parliament introduced 18 new provisions after public participation had closed and failed to explain why citizens’ views were rejected, effectively limiting meaningful public scrutiny. The problem is driven by the lack of accessible, citizen-friendly tools that track public spending. Existing initiatives such as Mzalendo and International Budget Partnership Kenya improve transparency, but they still require users to navigate technical documents that many citizens cannot easily understand. An AI-powered civic engagement tool that simplifies pending legislation into plain-language summaries for different citizens, tracks public participation opportunities and deadlines, surfaces how elected MPs voted on key bills and why, and answers citizen questions with sourced excerpts from official bill
text delivered over WhatsApp for accessibility could improve transparency, rebuild public trust, and strengthen democratic participation in Kenya while protecting citizen privacy and avoiding political bias.


### Target User
| Dimension | Detail |
| --- | --- |
| **Primary user** | A young Kenyan voter, student, or informal worker who relies on WhatsApp for daily information. |
| **Tech comfort** | Comfortable with WhatsApp texts and mobile data; has email access on their phone to copy/paste and send generated memoranda. |
| **Language** | English (English-only text today, with translation-ready locale dictionaries in data/strings.py). |
| **Current workflow** | Interacts with the WhatsApp bot to verify bill details, look up MP vote lists, and copy/paste generated memoranda into their email client. |

### The Specific Gap
* **What's already there:** The official Parliament of Kenya portal, Hansard transcript publications, and watchdog websites like Mzalendo.
* **Why it falls short:** Information is buried in 100+ page legal PDF documents written in highly technical English. Searching for how an MP voted requires reading massive textual records, and submitting a memorandum requires formal writing and email access, which is a structural barrier for mobile-first citizens.
* **The gap we fill:** A conversational WhatsApp bot that:
  - Translates and simplifies bills into short summaries customized by persona (e.g., student, small business owner, farmer).
  - Enables instant MP voting history lookups by county and constituency.
  - Outlines local public participation calendars and venues.
  - Automatically drafts formal, formatted written memoranda using the citizen's raw feedback to easily submit to Parliament via email.

### Why It Matters
When citizens face massive information barriers, public participation becomes performative, leading to policy alienation and civil unrest. By translating dense bills into custom, easy-to-read mobile messages and providing ready-to-send memorandum drafts directly on WhatsApp, we close the gap between citizens and lawmakers. This gives everyday Kenyans the agency to submit their inputs and hold their elected representatives accountable before laws are enacted.

## Run Instructions
### Prerequisites
* Python 3.10+
* [Add any other dependencies: Node.js, Docker, API keys, etc.]

### Quick Start
```bash
# 1. Clone the repo
git clone https://github.com/KrystalxGerald/paza.git
cd paza

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
cp .env.example .env
# Edit .env with your API keys

# 5. Run the project
python src/main.py
```

## 📁 Project Structure
```text
.
├── README.md                   ← You are here
├── docs/
│   └── problem-statement.md    ← Detailed problem breakdown
├── src/
│   └── main.py                 ← Entry point
├── notebooks/
│   └── exploration.ipynb       ← Experiments & prototyping
├── data/
│   └── .gitkeep                ← Sample / reference data
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Approach & Architecture
```text
[User] → [WhatsApp / Web App] → [Backend / API] → [LLM / RAG Pipeline] → [Response]
```

## License
MIT © [Team Name], 2026
