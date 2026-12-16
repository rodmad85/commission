# Copyright 2026 Madooit
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Sale Commission Rule Base",
    "summary": "Allow each commission rule section to have its own calculation base",
    "version": "18.0.1.0.0",
    "author": "Madooit,Odoo Community Association (OCA)",
    "category": "Invoicing",
    "license": "AGPL-3",
    "depends": ["commission_oca", "sale_commission_oca_product_criteria"],
    "website": "https://github.com/OCA/commission",
    "maintainers": ["rodmad85"],
    "data": [
        "views/commission_views.xml",
    ],
    "installable": True,
}
