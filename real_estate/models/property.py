
from odoo import models, fields, api
from odoo.exceptions import AccessError, ValidationError
class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'
    _inherit = ['image.mixin']
    name = fields.Char(string='Property Name', required=True, index=True)
    created_date = fields.Char(string='Created Date')
    description = fields.Text(string='Description')
    agent_id = fields.Many2one('res.users', string='Agent', default=lambda self: self.env.user, index=True)
    price = fields.Float(string='Monthly Rent', required=True, groups="real_estate.group_property_manager" )    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    bathrooms = fields.Integer(string="Bathrooms", default=0)
    available_from = fields.Date(string="Available From")
    deposit_required = fields.Float(string="Deposit Required", default=0.0)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string='square Feet')
    image_1920 = fields.Image("Image", max_width=1920, max_height=1920)
    available = fields.Boolean(string='Available', default=True, index=True) 
    created_from_api = fields.Boolean(string='Available', default=False, readonly=True) 
    external_id = fields.Text(string='External ID')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)
    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})
    def mark_as_occupied(self):
        """Mark property as occupied"""
        for record in self:
            record.write({'available': False, 'description': record.name})
    def get_available_properties(self):
        available_properties = self.search([('available', '=', True)]).mapped('name')
        self.write({'description': ', '.join(available_properties)})

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': False,
        })
        return super().copy(default)

    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')    
    lease_count = fields.Integer(
        string='Lease Count',
        compute='_compute_lease_count',
    )

    
    monthly_revenue = fields.Float(
        string="Monthly Revenue",
        compute='_compute_monthly_revenue'
    )

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))

    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for record in self:
            record.lease_count = len(record.lease_ids)

    def action_view_lease(self):
        leases = self.mapped('lease_ids')
        if not leases:
            return {'type': 'ir.actions.act_window_close'}

        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_lease')
        action['context'] = {}
        if len(self) == 1:
            action['context']['default_property_id'] = self.id
        if len(leases) > 1:
            action['domain'] = [('id', 'in', leases.ids)]
        else:
            action['views'] = [(self.env.ref('real_estate.view_lease_form').id, 'form')]
            action['res_id'] = leases.id
        return action


    def _cron_auto_change_price(self):
        properties = self.search([])
        for property in properties:
            property.write({'price': property.price*1.1})

     # === VALIDATION ===
    @api.constrains('price')
    def _check_price(self):
        """Ensure price is positive"""
        for record in self:
            if record.price <= 0:
                raise ValidationError("Price must be positive")
    @api.constrains('available_from')
    def _available_from(self):
        """Ensure available_from is a valid date"""
        for record in self:
            if record.available_from < fields.Date.today():
                raise ValidationError("Available from date must be today or in the future")
    @api.constrains('bedrooms')
    def _check_bedrooms(self):
        """Ensure bedrooms is a valid number"""
        for record in self:
            if record.bedrooms <= 5:
                raise ValidationError("Bedrooms must be greater than 5")
    
    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)
    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/property/excel_export/{self.id}',
            'target': 'self',
        }