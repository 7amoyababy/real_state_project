from odoo import models, fields
from odoo.exceptions import UserError


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)
    is_tenant_created = fields.Boolean(string='Is Tenant Created', readonly=True, default=False)

    def toggle_active(self):
        res = super().toggle_active()
        for rec in self:
            rec.write({'description': 'restored'})
        return res

    def create_tenant(self):
        self.ensure_one()
        tenant = self.env['real_estate.tenant'].create({
            'name': self.name,
            'property_type': self.property_type,
            'email': self.email_from,
            'phone': self.phone,
        })
        self.is_tenant_created = True
        return tenant

    def write(self, vals):
        if 'expected_revenue' in vals:
            revenue = vals['expected_revenue'] or 0
            if revenue > 5000:
                vals['description'] = f"Expected Revenue: {revenue}"
            else:
                raise UserError("Expected Revenue must be greater than 5000")
        return super().write(vals)