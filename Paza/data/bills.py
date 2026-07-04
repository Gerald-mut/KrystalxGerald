# data/bills.py
# Schema: one entry per bill type, with a summary written for each persona,
# plus a "clauses" map (topic -> clause number) used for source citations
# elsewhere in the app (e.g. Ask Civic AI answers referencing this bill).
#
# UPDATED: bill types are now Health, Finance, and Forest Conservation.
# Personas are now: student, employee, farmer, small_business_owner
# (general_citizen has been removed per current scope).

BILLS = {
    "health bill": {
        "title": "The Health Bill 2026",
        "status": "Committee Stage",
        "verified": False,
        "provenance": "Representative draft based on Kenya Gazette Supplement No. 12",
        "source": "National Assembly Gazette Supplement No. 12 of 2026",
        "summaries": {
            "student": (
                "Expands coverage for student health insurance under university "
                "medical schemes and increases funding for campus health centers."
            ),
            "employee": (
                "Introduces a revised employer contribution rate to the national "
                "health insurance fund, changing monthly payroll deductions."
            ),
            "farmer": (
                "Establishes mobile health outreach programs for rural and "
                "farming communities, including subsidized clinic access."
            ),
            "small_business_owner": (
                "Requires businesses above a certain staff size to register "
                "employees for health cover, with penalties for non-compliance."
            ),
        },
        "clauses": {
            "insurance_contribution": "Clause 14",
            "rural_outreach": "Clause 22",
        },
    },
    "finance bill": {
        "title": "The Finance Bill 2026",
        "status": "Committee Stage",
        "verified": False,
        "provenance": "Representative draft based on Kenya Finance Bill draft publication",
        "source": "National Assembly Gazette Supplement No. 35 of 2026",
        "summaries": {
            "student": (
                "Reduces VAT relief on some digital learning tools and adjusts "
                "student financing provisions, which may raise the cost of online "
                "courses and e-books."
            ),
            "employee": (
                "Introduces a new housing levy tier and adjusts PAYE bands — most "
                "salaried workers will see a small change in take-home pay."
            ),
            "farmer": (
                "Removes VAT exemption on select fertilizers and pesticides, "
                "raising input costs for smallholder farming."
            ),
            "small_business_owner": (
                "Changes the VAT registration threshold, which may bring more "
                "small retailers into the VAT net starting next financial year."
            ),
        },
        "clauses": {
            "vat": "Clause 24",
            "housing_levy": "Clause 12",
            "student_financing": "Clause 31",
        },
    },
    "forest conservation bill": {
        "title": "The Forest Conservation and Management (Amendment) Bill",
        "status": "First Reading",
        "verified": False,
        "provenance": "Representative draft based on Forest Conservation and Management Act amendments",
        "source": "National Assembly Gazette Supplement No. 48 of 2026",
        "summaries": {
            "student": (
                "Introduces new environmental studies requirements tied to "
                "national conservation targets, relevant if you're in a related field."
            ),
            "employee": (
                "Limited direct effect on salaried employment, unless your "
                "employer operates in forestry, logging, or land use sectors."
            ),
            "farmer": (
                "Restricts land clearing near gazetted forest boundaries and "
                "introduces new permit requirements for agricultural expansion "
                "near forest reserves."
            ),
            "small_business_owner": (
                "Businesses involved in timber, charcoal, or land development "
                "near forest areas face stricter licensing and compliance rules."
            ),
        },
        "clauses": {
            "land_clearing_permits": "Clause 17",
            "gazetted_boundaries": "Clause 9",
        },
    },
}

PERSONAS = ["student", "employee", "farmer", "small_business_owner"]

PERSONA_LABELS = {
    "student": "Student",
    "employee": "Employee",
    "farmer": "Farmer",
    "small_business_owner": "Small Business Owner",
}
