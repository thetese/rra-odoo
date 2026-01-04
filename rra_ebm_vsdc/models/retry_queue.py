# -*- coding: utf-8 -*-
import logging
from datetime import datetime, timedelta

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


class RRARetryQueue(models.Model):
    _name = 'rra.retry.queue'
    _description = 'RRA VSDC Retry Queue'
    _order = 'create_date desc'

    invoice_id = fields.Many2one('account.move', string='Invoice', required=True, ondelete='cascade')
    vsdc_device_id = fields.Many2one('rra.vsdc.device', string='VSDC Device', required=True, ondelete='cascade')

    state = fields.Selection([
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ], string='State', default='pending', required=True)

    attempt_count = fields.Integer(string='Attempts', default=0)
    max_attempts = fields.Integer(string='Max Attempts', default=5)
    next_retry = fields.Datetime(string='Next Retry', compute='_compute_next_retry', store=True)

    error_message = fields.Text(string='Error Message')
    last_attempt = fields.Datetime(string='Last Attempt')
    success_date = fields.Datetime(string='Success Date')

    payload = fields.Text(string='Payload', help='Cached RRA payload')

    @api.depends('attempt_count', 'last_attempt')
    def _compute_next_retry(self):
        """Calculate next retry time with exponential backoff"""
        for record in self:
            if record.state in ('success', 'failed'):
                record.next_retry = False
            elif record.attempt_count == 0:
                record.next_retry = fields.Datetime.now()
            else:
                delay_minutes = 5 * (2 ** (record.attempt_count - 1))
                delay_minutes = min(delay_minutes, 1440)
                record.next_retry = record.last_attempt + timedelta(minutes=delay_minutes)

    @api.model
    def process_retry_queue(self):
        """Cron job to process pending retries"""
        pending_items = self.search([
            ('state', '=', 'pending'),
            ('next_retry', '<=', fields.Datetime.now()),
            ('attempt_count', '<', self.max_attempts),
        ], limit=50)

        _logger.info(f'Processing {len(pending_items)} pending VSDC retries')

        for item in pending_items:
            try:
                item._attempt_send()
            except Exception as e:
                _logger.error(f'Retry queue item {item.id} failed: {str(e)}')

        return True

    def _attempt_send(self):
        """Attempt to send invoice to VSDC"""
        self.ensure_one()

        self.write({
            'state': 'processing',
            'attempt_count': self.attempt_count + 1,
            'last_attempt': fields.Datetime.now(),
        })

        try:
            self.invoice_id._send_to_vsdc()

            self.write({
                'state': 'success',
                'success_date': fields.Datetime.now(),
            })

            _logger.info(f'Successfully sent invoice {self.invoice_id.name} to VSDC on retry')

        except Exception as e:
            error_msg = str(e)
            _logger.error(f'Retry attempt {self.attempt_count} failed for invoice {self.invoice_id.name}: {error_msg}')

            if self.attempt_count >= self.max_attempts:
                self.write({
                    'state': 'failed',
                    'error_message': f'Max retries exceeded. Last error: {error_msg}',
                })

                self.invoice_id.write({
                    'rra_transmission_status': 'failed',
                    'rra_error_message': f'Failed after {self.attempt_count} attempts: {error_msg}',
                })
            else:
                self.write({
                    'state': 'pending',
                    'error_message': error_msg,
                })

    def action_retry_now(self):
        """Manual retry action"""
        for record in self:
            if record.state in ('pending', 'failed'):
                record.write({'state': 'pending', 'next_retry': fields.Datetime.now()})
                record._attempt_send()

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Retry Initiated'),
                'message': _('Manual retry has been initiated'),
                'type': 'info',
            }
        }

    def action_cancel(self):
        """Cancel retry attempts"""
        self.write({'state': 'failed', 'error_message': 'Manually cancelled'})

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Retry Cancelled'),
                'message': _('Retry attempts have been cancelled'),
                'type': 'warning',
            }
        }
