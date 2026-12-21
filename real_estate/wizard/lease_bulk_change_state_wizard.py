from odoo import models, fields

class LeaseWizard(models.TransientModel):
    _name = 'lease.bulk.change.state.wizard'
    _description = 'Bulk Change Lease State'
    
    lease_ids = fields.Many2many('real_estate.lease', string='Leases', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled')
    ], string='New State', required=True)
    
    def change_state(self):
        self.ensure_one()
        self.lease_ids.write({'state': self.state})

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Lease State Updated',
                'message': 'Updated the state of selected leases.' ,
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }