from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import timedelta
class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(string='Maintenance Reference', required=True, readonly=True, default='New', tracking=True)
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease', domain="[('state', '=', 'active')]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    total_cost = fields.Float(compute='_compute_total_cost', store=True)
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')
    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for request in self:
            request.total_cost =  request.actual_cost + request.actual_cost * 0.30

    def _check_date_value(self, value):
        if value and fields.Date.to_date(value) < fields.Date.context_today(self):
            raise ValidationError("Can't make a maintenance request for a past date.")

    def write(self, vals):
        self._check_date_value(vals.get('scheduled_date'))
        return super().write(vals)

    @api.model
    def create(self, vals):
        """Override create to generate Payment reference"""
        vals['name'] = self.env['ir.sequence'].next_by_code(
            'real_estate.maintenance')
        return super(MaintenanceRequest, self).create(vals)


    
    def _cron_auto_complete_task(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        not_completed_tasks = self.search([
            ('state', '!=','done'),
        ])
        for task in not_completed_tasks:
            if task.scheduled_date:
                if task.scheduled_date < today:
                    task.write({'state' : 'done'})
            else:
                task.write({'scheduled_date' : tomorrow})