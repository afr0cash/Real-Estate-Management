from odoo import api, fields, models


class EstateAgent(models.Model):
    _name = "estate.agent"
    _description = "Real Estate Agent"
    _order = "name"

    name = fields.Char(required=True)
    email = fields.Char()
    phone = fields.Char()
    license_no = fields.Char(string="License #")
    bio = fields.Text()
    active = fields.Boolean(default=True)
    listing_ids = fields.One2many("estate.listing", "agent_id", string="Listings")
    lead_ids = fields.One2many("estate.lead", "agent_id", string="Leads")
    listing_count = fields.Integer(compute="_compute_listing_count")
    lead_count = fields.Integer(compute="_compute_lead_count")

    @api.depends("listing_ids")
    def _compute_listing_count(self):
        for agent in self:
            agent.listing_count = len(agent.listing_ids)

    @api.depends("lead_ids")
    def _compute_lead_count(self):
        for agent in self:
            agent.lead_count = len(agent.lead_ids)

