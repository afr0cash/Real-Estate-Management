from datetime import timedelta

from odoo import api, fields, models


class EstateLead(models.Model):
    _name = "estate.lead"
    _description = "Real Estate Lead"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(required=True, tracking=True)
    email = fields.Char()
    phone = fields.Char()
    stage = fields.Selection(
        [
            ("new", "New"),
            ("contacted", "Contacted"),
            ("qualified", "Qualified"),
            ("won", "Won"),
            ("lost", "Lost"),
        ],
        default="new",
        tracking=True,
    )
    interest_level = fields.Selection(
        [("hot", "Hot"), ("warm", "Warm"), ("cold", "Cold")],
        default="warm",
        tracking=True,
    )
    listing_id = fields.Many2one("estate.listing", ondelete="set null")
    agent_id = fields.Many2one("estate.agent", ondelete="set null")
    expected_amount = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id)
    notes = fields.Text()
    next_action_date = fields.Date()
    last_followup_date = fields.Date()
    followup_count = fields.Integer(default=0)
    days_since_last_contact = fields.Integer(compute="_compute_days_since_last_contact", store=False)

    @api.depends("last_followup_date")
    def _compute_days_since_last_contact(self):
        today = fields.Date.context_today(self)
        for lead in self:
            if lead.last_followup_date:
                lead.days_since_last_contact = (today - lead.last_followup_date).days
            else:
                lead.days_since_last_contact = False

    def action_mark_contacted(self):
        self.write({"stage": "contacted"})

    def action_mark_qualified(self):
        self.write({"stage": "qualified"})

    def action_mark_won(self):
        self.write({"stage": "won"})

    def action_mark_lost(self):
        self.write({"stage": "lost"})

    @api.model
    def cron_send_lead_followups(self):
        template = self.env.ref("real_estate_management.estate_lead_followup_mail_template", raise_if_not_found=False)
        if not template:
            return
        today = fields.Date.context_today(self)
        threshold_date = today - timedelta(days=3)
        leads = self.search(
            [
                ("stage", "in", ["new", "contacted"]),
                ("last_followup_date", "=", False),
                ("create_date", "<=", threshold_date),
            ]
        )
        for lead in leads:
            template.with_context(email_to=lead.email).send_mail(lead.id, force_send=True, raise_exception=False)
            lead.write(
                {
                    "last_followup_date": today,
                    "followup_count": lead.followup_count + 1,
                }
            )

