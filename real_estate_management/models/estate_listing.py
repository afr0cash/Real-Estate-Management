from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstateListing(models.Model):
    _name = "estate.listing"
    _description = "Real Estate Listing"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "availability_date desc, name"

    name = fields.Char(required=True, tracking=True)
    reference = fields.Char(default=lambda self: self._generate_reference(), copy=False, readonly=True)
    property_type = fields.Selection(
        [
            ("house", "House"),
            ("apartment", "Apartment"),
            ("condo", "Condominium"),
            ("land", "Land"),
            ("commercial", "Commercial"),
        ],
        default="house",
        required=True,
    )
    description = fields.Text()
    address = fields.Char()
    city = fields.Char()
    state = fields.Char()
    zipcode = fields.Char()
    bedrooms = fields.Integer()
    bathrooms = fields.Integer()
    square_feet = fields.Integer()
    price = fields.Monetary(currency_field="currency_id", required=True, tracking=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id)
    availability_date = fields.Date(default=fields.Date.today)
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("listed", "Listed"),
            ("under_offer", "Under Offer"),
            ("sold", "Sold"),
            ("archived", "Archived"),
        ],
        default="draft",
        tracking=True,
    )
    agent_id = fields.Many2one("estate.agent", tracking=True)
    lead_ids = fields.One2many("estate.lead", "listing_id", string="Leads")
    payment_ids = fields.One2many("estate.payment", "listing_id", string="Payments")
    lead_count = fields.Integer(compute="_compute_lead_count")
    payment_count = fields.Integer(compute="_compute_payment_count")
    total_payments = fields.Monetary(compute="_compute_payment_totals", currency_field="currency_id")
    balance_due = fields.Monetary(compute="_compute_payment_totals", currency_field="currency_id")

    def _generate_reference(self):
        return self.env["ir.sequence"].next_by_code("estate.listing") or "NEW"

    @api.depends("lead_ids")
    def _compute_lead_count(self):
        for listing in self:
            listing.lead_count = len(listing.lead_ids)

    @api.depends("payment_ids")
    def _compute_payment_count(self):
        for listing in self:
            listing.payment_count = len(listing.payment_ids)

    @api.depends("payment_ids.amount", "price")
    def _compute_payment_totals(self):
        for listing in self:
            total = sum(listing.payment_ids.mapped("amount"))
            listing.total_payments = total
            listing.balance_due = listing.price - total

    def action_mark_listed(self):
        self.write({"status": "listed"})

    def action_mark_under_offer(self):
        self.write({"status": "under_offer"})

    def action_mark_sold(self):
        self.write({"status": "sold"})

    def action_archive(self):
        self.write({"status": "archived"})

    @api.constrains("price")
    def _check_positive_price(self):
        for record in self:
            if record.price <= 0:
                raise ValidationError("Listing price must be positive.")

