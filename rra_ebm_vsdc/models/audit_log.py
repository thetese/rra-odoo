# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import api, fields, models


class RRAAuditLog(models.Model):
    _name = 'rra.ebm.audit.log'
    _description = 'RRA EBM Audit Log'
    _order = 'timestamp desc'
    _rec_name = 'timestamp'

    timestamp = fields.Datetime(string='Timestamp', required=True, default=fields.Datetime.now, index=True)

    vsdc_device_id = fields.Many2one('rra.vsdc.device', string='VSDC Device', ondelete='set null', index=True)
    endpoint = fields.Char(string='API Endpoint', required=True)

    request_payload = fields.Text(string='Request Payload')
    response_payload = fields.Text(string='Response Payload')

    success = fields.Boolean(string='Success', default=False, index=True)

    user_id = fields.Many2one('res.users', string='User', default=lambda self: self.env.user, ondelete='set null')
    company_id = fields.Many2one('res.company', string='Company', related='vsdc_device_id.company_id', store=True)

    @api.model
    def cleanup_old_logs(self, days=90):
        """Cron job to clean up old audit logs"""
        cutoff_date = fields.Datetime.now() - timedelta(days=days)

        old_logs = self.search([('timestamp', '<', cutoff_date)])
        count = len(old_logs)

        old_logs.unlink()

        return count
