from odoo import http
from odoo.http import request
from werkzeug.urls import url_quote
from odoo.addons.portal.controllers.portal import CustomerPortal  # type: ignore[import-not-found]


class TenantController(http.Controller):

    @http.route('/tenants', type='http', auth='public', website=True)
    def tenant_listing(self, **kw):
        """
        Main listing page - shows all available Tenants
        Real-world: This is your public-facing Tenant search
        """
     

        # Build search domain
        domain = [('active', '=', True)]

        # Fetch Tenants (sudo for public access)
        Tenant = request.env['real_estate.tenant'].sudo()
        tenants = Tenant.search(domain, order='create_date desc', limit=20)

        # Get filter options for dropdowns
        # Map selection values to mock objects for the template
        tenant_statuses_selection = Tenant._fields['property_type'].selection
        tenant_statuses = [{'id': k, 'name': v} for k, v in tenant_statuses_selection]

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
            'tenant_statuses': tenant_statuses,
            'search_filters': kw,  # Pass back for selected state
        })