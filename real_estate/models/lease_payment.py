from odoo import models, fields, api
from odoo.exceptions import ValidationError

class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'
    
    name = fields.Char(string='Lease Payment Reference', required=True, readonly=True, default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade', domain="[('state', '=', 'active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one(
        'real_estate.payment.method',
        string='Payment Method',
    )

    @api.model
    def create(self, vals):
            """Override create to generate Payment reference"""
            vals['name'] = self.env['ir.sequence'].next_by_code(
                'real_estate.payment')
            return super(LeasePayment, self).create(vals)


    @api.constrains('payment_method_id')
    def _check_payment_method(self):
        """Ensure payment method is matched with tenant's preferred payment method"""
        for record in self:
            if record.payment_method_id != record.lease_id.tenant_id.preferred_payment_method_id:
                raise ValidationError("Payment method is not matched with tenant's preferred payment method.")
