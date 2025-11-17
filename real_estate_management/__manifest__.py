{
    "name": "Real Estate Management",
    "summary": "Manage real estate listings, agents, payments, leads, and follow-up emails.",
    "version": "1.0.0",
    "category": "Sales/CRM",
    "author": "Your Company",
    "depends": ["mail", "base"],
    "data": [
        "security/ir.model.access.csv",
        "data/estate_sequence_data.xml",
        "data/estate_mail_template.xml",
        "data/estate_cron.xml",
        "views/estate_menus.xml",
        "views/estate_listing_views.xml",
        "views/estate_agent_views.xml",
        "views/estate_lead_views.xml",
        "views/estate_payment_views.xml",
    ],
    "application": True,
    "license": "LGPL-3",
}

