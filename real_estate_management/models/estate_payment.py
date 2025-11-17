from odoo import fields, models


class EstatePayment(models.Model):
    _name = "estate.payment"
    _description = "Real Estate Payment"
    _order = "payment_date desc"

    listing_id = fields.Many2one("estate.listing", required=True, ondelete="cascade")
    buyer_name = fields.Char(required=True)
    amount = fields.Monetary(required=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id)
    payment_date = fields.Date(default=fields.Date.today)
    payment_method = fields.Selection(
        [
            ("wire", "Wire Transfer"),
            ("check", "Check"),
            ("cash", "Cash"),
            ("financing", "Financing"),
        ],
        default="wire",
    )
    reference = fields.Char()
    notes = fields.Text()

