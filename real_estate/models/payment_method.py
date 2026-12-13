from odoo import fields, models

class PaymentMethods(models.Model):
    _name = 'real_estate.payment.method'
    _description = 'Lease Payment Method'
    _order = 'name'

    name = fields.Char(string='Payment Method', required=True)