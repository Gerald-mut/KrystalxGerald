# data/documents.py
# Schema: short, self-contained text chunks for Ask Civic AI's retrieval search.
# Each chunk covers ONE fact so keyword/TF-IDF matching stays precise.
#
# CIVIC_SCOPE_KEYWORDS is used to restrict Ask Civic AI to questions about
# bills and civic processes only — anything that doesn't match at least one
# in-scope keyword should get OUT_OF_SCOPE_MESSAGE instead of a weak/irrelevant
# document match. This is what keeps the feature trustworthy: it should say
# "I don't cover that" rather than guess.

DOCUMENT_CHUNKS = [
    {
        "text": (
            "VAT (Value Added Tax) is a consumption tax charged on the supply of "
            "taxable goods and services in Kenya, currently set at 16% for "
            "standard-rated supplies under the VAT Act."
        ),
        "source": "Finance Bill 2026",
        "clause": "Clause 24",
    },
    {
        "text": (
            "The Housing Levy is a mandatory deduction of 1.5% of gross monthly "
            "income, matched by the employer, directed toward the Affordable "
            "Housing Fund."
        ),
        "source": "Affordable Housing Bill",
        "clause": "Clause 12",
    },
    {
        "text": (
            "Public participation in the legislative process is provided for "
            "under Article 118 of the Constitution, which requires Parliament "
            "to facilitate public involvement in its business."
        ),
        "source": "Constitution of Kenya",
        "clause": "Article 118",
    },
    {
        "text": (
            "A bill becomes an Act of Parliament once it has passed all required "
            "readings, been approved by the relevant committee, and received "
            "presidential assent."
        ),
        "source": "Standard Legislative Process Guide",
        "clause": "General procedure",
    },
    {
        "text": (
            "The Finance Bill 2026 revises the value-added tax registration "
            "threshold, requiring more small businesses with lower annual "
            "turnover to register than under the previous threshold."
        ),
        "source": "Finance Bill 2026",
        "clause": "Clause 19",
    },
    {
        "text": (
            "The Data Protection (Amendment) Bill introduces stricter consent "
            "requirements for organizations collecting personal data, including "
            "clearer disclosure of how data will be used."
        ),
        "source": "Data Protection (Amendment) Bill",
        "clause": "Clause 9",
    },
    {
        "text": (
            "Committee stage is the point in the legislative process where a "
            "bill is reviewed clause by clause, and where public submissions "
            "from participation sessions are formally considered."
        ),
        "source": "Standard Legislative Process Guide",
        "clause": "General procedure",
    },
    {
        "text": (
            "Hansard is the official transcript of parliamentary proceedings, "
            "including the record of how each Member of Parliament voted on a "
            "given bill."
        ),
        "source": "Parliamentary Records Guide",
        "clause": "General reference",
    },
]

# Keywords used to decide whether a user's free-text question falls within
# CivicLens AI's intended scope (bills + civic process) before running it
# through document search. Keep this list growing as you add more chunks/topics.
CIVIC_SCOPE_KEYWORDS = [
    "bill", "act", "vat", "tax", "levy", "housing", "finance",
    "parliament", "mp", "vote", "voting", "hansard", "committee",
    "public participation", "participation", "constitution", "clause",
    "reading", "law", "legislation", "data protection", "budget",
    "county", "constituency", "civic",
]

OUT_OF_SCOPE_MESSAGE = (
    "I'm only able to answer questions about bills and civic processes, using "
    "official documents like Finance Bills, Hansard, and Committee Reports. "
    "Try asking something like 'What is VAT?' or 'What is committee stage?'"
)

NO_CONFIDENT_MATCH_MESSAGE = (
    "I couldn't find an official source that confidently answers that. "
    "Try rephrasing, or ask about a specific bill, tax, or civic process term."
)
