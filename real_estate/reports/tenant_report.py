
# -*- coding: utf-8 -*-
from odoo import api, fields, models
from datetime import datetime, timedelta
class TenantReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
            """
            Override to add custom data to report context
            """
            tenants = self.env['real_estate.tenant'].browse(docids)
            total_tenants = len(tenants)
            

            return {
                'doc_ids': docids,
                'doc_model': 'real_estate.tenant',
                'docs': tenants,
                'total_tenants': total_tenants,
                'report_date': datetime.now(),
            }