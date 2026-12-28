from odoo import models, fields, api
from odoo.exceptions import UserError, AccessError, ValidationError
class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    def get_tenant_name(self):
        """Get Tenant Name"""
        if not self.env.user.has_group('real_estate.group_tenant_manager'):
            raise AccessError("Only Tenant Managers can mark tenants as available.")

        for record in self:
            record.write({'notes': record.name})
            
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', required=True, index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    active = fields.Boolean(string='Active', default=True)
    notes = fields.Text(string='Notes')
    external_id = fields.Text(string='External ID')

    user_id = fields.Many2one('res.users', string='Related User', index=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    preferred_payment_method_id = fields.Many2one(
          'real_estate.payment.method',
          string='Payment Method',
      )
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string="Property Type", default="villa")
    age = fields.Integer(string='Age', compute='_compute_age')

    @api.constrains('date_of_birth')
    def _compute_age(self):
        today = fields.Date.today()
        for rec in self:
            dob = rec.date_of_birth
            rec.age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day)) if dob else 0
            if rec.age < 20:
                raise ValidationError(
                    "you are too young to rent here go take your pocket money from your father"
                )

    @api.model
    def create(self, vals):
        if not (vals.get('email') or '').strip():
            raise UserError("Email is required to create a tenant.")
        return super(Tenant, self).create(vals)

    def copy(self, default=None):
        if self.property_type == 'villa':
            raise UserError("A tenant with property type Villa cannot be duplicated.")
        default = dict(default or {})
        default['notes'] = 'not villa'
        return super().copy(default)
    lease_count = fields.Integer(
            string='Lease Count',
            compute='_compute_lease_count',
        )

    
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')
    paid_amount = fields.Float(
        string="Paid Amount",
        compute='_compute_paid_amount'
    )

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_paid_amount(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state == 'active' 
            )
            record.paid_amount = sum(active_leases.mapped('monthly_rent'))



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
                action['context']['default_tenant_id'] = self.id
            if len(leases) > 1:
                action['domain'] = [('id', 'in', leases.ids)]
            else:
                action['views'] = [(self.env.ref('real_estate.view_lease_form').id, 'form')]
                action['res_id'] = leases.id
            return action


    # === VALIDATION ===
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        """Ensure end date is after start date"""
        for record in self:
            if record.start_date and record.end_date:
                if record.end_date <= record.start_date:
                    raise ValidationError("End date must be after start date")

    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    ]

    @api.constrains('phone', 'mobile')
    def _check_phone_mobile(self):
        """Ensure phone or mobile is provided"""
        for record in self:
            if record.phone == record.mobile:
                raise ValidationError("Both phone and mobile must be unique. They cannot be the same.")

    def action_print_tenant_summary(self):
            self.ensure_one()
            return self.env.ref('real_estate.action_report_tenant_summary').report_action(self)
    created_from_api = fields.Boolean(string='Available', default=False, readonly=True) 
    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/tenant/excel_export/{self.id}',
            'target': 'self',
        }