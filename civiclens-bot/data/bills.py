 
# data/bills.py
# Schema: one entry per bill, with a summary written for each persona,
# plus a "clauses" map (topic -> clause number) used for source citations
# elsewhere in the app (e.g. Ask Civic AI answers referencing this bill).

BILLS = {
    "finance bill 2026": {
        "title": "The Finance Bill 2026",
        "status": "Committee Stage",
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
            "small_business_owner": (
                "Changes the VAT registration threshold, which may bring more "
                "small retailers into the VAT net starting next financial year."
            ),
            "farmer": (
                "Removes VAT exemption on select fertilizers and pesticides, "
                "raising input costs for smallholder farming."
            ),
            "general_citizen": (
                "Overall, this bill raises some consumer taxes while introducing "
                "a mandatory housing levy on formal income."
            ),
        },
        "clauses": {
            "vat": "Clause 24",
            "housing_levy": "Clause 12",
            "student_financing": "Clause 31",
        },
    },
    "affordable housing bill": {
        "title": "The Affordable Housing Bill",
        "status": "Public Participation",
        "summaries": {
            "student": (
                "Doesn't directly affect tuition, but the housing levy funding it "
                "is deducted from any salaried income, including paid internships."
            ),
            "employee": (
                "Introduces a mandatory housing levy deducted from gross salary, "
                "matched by employers, to fund affordable housing units."
            ),
            "small_business_owner": (
                "No direct levy on business income, but employees on your payroll "
                "will have the levy deducted, affecting net payroll costs."
            ),
            "farmer": (
                "Mostly targets urban housing; limited direct effect unless you "
                "also hold formal employment income."
            ),
            "general_citizen": (
                "Introduces a nationwide housing levy on salaried income to fund "
                "affordable housing construction."
            ),
        },
        "clauses": {
            "housing_levy": "Clause 12",
            "fund_administration": "Clause 8",
        },
    },
    "data protection amendment bill": {
        "title": "The Data Protection (Amendment) Bill",
        "status": "First Reading",
        "summaries": {
            "student": (
                "Strengthens rules on how universities and edtech platforms can "
                "store and use your personal data."
            ),
            "employee": (
                "Tightens requirements on employers handling staff data, such as "
                "payroll records and biometric attendance."
            ),
            "small_business_owner": (
                "Adds compliance requirements if your business collects customer "
                "data, including stricter consent and storage rules."
            ),
            "farmer": (
                "Relevant if you use digital farming apps or mobile money-linked "
                "agri-platforms that collect your data."
            ),
            "general_citizen": (
                "Strengthens your rights over how any organization collects, "
                "stores, and shares your personal data."
            ),
        },
        "clauses": {
            "consent_requirements": "Clause 9",
            "data_storage": "Clause 15",
        },
    },
}

PERSONAS = ["student", "employee", "small_business_owner", "farmer", "general_citizen"]

PERSONA_LABELS = {
    "student": "Student",
    "employee": "Employee",
    "small_business_owner": "Small Business Owner",
    "farmer": "Farmer",
    "general_citizen": "General Citizen",
}

