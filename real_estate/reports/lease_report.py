
# -*- coding: utf-8 -*-
from odoo import api, fields, models
from datetime import datetime, timedelta
class LeaseReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_lease_summary'
    _description = 'Lease Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
            """
            Override to add custom data to report context
            """
            leases = self.env['real_estate.lease'].browse(docids)
            total_leases = len(leases)
            

            return {
                'doc_ids': docids,
                'doc_model': 'real_estate.lease',
                'docs': leases,
                'total_leases': total_leases,
                'report_date': datetime.now(),
            }