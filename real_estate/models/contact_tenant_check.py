
from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_tenant = fields.Boolean(
    string='Tenant',
    default=False
)