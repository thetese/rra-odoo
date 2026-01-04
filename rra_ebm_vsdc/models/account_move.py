# -*- coding: utf-8 -*-
import logging
from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = 'account.move'

    rra_rcpt_no = fields.Char(string='RRA Receipt No', readonly=True, copy=False, help='Receipt number from RRA VSDC')
    rra_internal_data = fields.Text(string='RRA Internal Data', readonly=True, copy=False)
    rra_rcpt_sign = fields.Char(string='RRA Receipt Signature', readonly=True, copy=False)
    rra_sdc_datetime = fields.Char(string='RRA SDC DateTime', readonly=True, copy=False)
    rra_mrc_no = fields.Char(string='RRA MRC No', readonly=True, copy=False)

    rra_transmission_status = fields.Selection([
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('queued', 'Queued for Retry'),
    ], string='RRA Transmission', default='pending', readonly=True, copy=False)

    rra_transmission_date = fields.Datetime(string='RRA Transmission Date', readonly=True, copy=False)
    rra_error_message = fields.Text(string='RRA Error Message', readonly=True, copy=False)

    vsdc_device_id = fields.Many2one('rra.vsdc.device', string='VSDC Device', readonly=True, copy=False)

    is_ebm_required = fields.Boolean(string='EBM Required', compute='_compute_is_ebm_required', store=False)

    @api.depends('move_type', 'company_id')
    def _compute_is_ebm_required(self):
        """Determine if invoice requires EBM transmission"""
        for record in self:
            record.is_ebm_required = record.move_type == 'out_invoice' and record.company_id.country_code == 'RW'

    def _post(self, soft=True):
        """Override to send to VSDC on invoice posting"""
        posted = super(AccountMove, self)._post(soft=soft)

        for move in posted:
            if move.is_ebm_required and move.rra_transmission_status == 'pending':
                try:
                    move._send_to_vsdc()
                except Exception as e:
                    _logger.error(f'Failed to send invoice {move.name} to VSDC: {str(e)}')
                    move._queue_for_retry(str(e))

        return posted

    def _send_to_vsdc(self):
        """Send invoice to VSDC device"""
        self.ensure_one()

        if not self.is_ebm_required:
            return

        license_rec = self.env['rra.ebm.license'].check_license_for_company(self.company_id.id)

        vsdc_device = self._get_vsdc_device()
        if not vsdc_device:
            raise UserError(_('No VSDC device configured for this invoice'))

        payload = self.env['rra.payload.builder'].build_sales_payload(self, vsdc_device)

        result = vsdc_device.send_sales_transaction(self, payload)

        if result['success']:
            self.write({
                'rra_rcpt_no': result.get('rcpt_no'),
                'rra_internal_data': result.get('internal_data'),
                'rra_rcpt_sign': result.get('rcpt_sign'),
                'rra_sdc_datetime': result.get('sdc_date_time'),
                'rra_mrc_no': result.get('mrc_no'),
                'rra_transmission_status': 'sent',
                'rra_transmission_date': fields.Datetime.now(),
                'vsdc_device_id': vsdc_device.id,
            })
            _logger.info(f'Invoice {self.name} successfully sent to VSDC. Receipt: {result.get("rcpt_no")}')
        else:
            raise UserError(_('VSDC transmission failed: %s') % result.get('error'))

    def _get_vsdc_device(self):
        """Determine which VSDC device to use for this invoice"""
        self.ensure_one()

        if self.pos_order_ids:
            pos_order = self.pos_order_ids[0]
            if pos_order.config_id.vsdc_device_id:
                return pos_order.config_id.vsdc_device_id

        vsdc_device = self.env['rra.vsdc.device'].search([
            ('company_id', '=', self.company_id.id),
            ('is_initialized', '=', True),
        ], limit=1)

        if not vsdc_device:
            raise UserError(_('No initialized VSDC device found for company %s') % self.company_id.name)

        return vsdc_device

    def _queue_for_retry(self, error_message):
        """Add failed transmission to retry queue"""
        self.ensure_one()

        vsdc_device = self._get_vsdc_device()

        self.env['rra.retry.queue'].create({
            'invoice_id': self.id,
            'vsdc_device_id': vsdc_device.id,
            'error_message': error_message,
            'state': 'pending',
        })

        self.write({
            'rra_transmission_status': 'queued',
            'rra_error_message': error_message,
        })

    def action_send_to_vsdc(self):
        """Manual action to send invoice to VSDC"""
        for record in self:
            if record.state != 'posted':
                raise UserError(_('Only posted invoices can be sent to VSDC'))

            try:
                record._send_to_vsdc()
            except Exception as e:
                record._queue_for_retry(str(e))
                raise

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Sent to VSDC'),
                'message': _('Invoice(s) successfully transmitted to RRA'),
                'type': 'success',
            }
        }

    def action_view_rra_details(self):
        """View RRA receipt details"""
        self.ensure_one()

        return {
            'name': _('RRA Receipt Details'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'new',
            'context': {'show_rra_details': True},
        }


class PosOrder(models.Model):
    _inherit = 'pos.order'

    def _create_invoice(self, move_vals):
        """Override to mark POS invoices for EBM transmission"""
        move = super(PosOrder, self)._create_invoice(move_vals)

        if self.config_id.ebm_enabled and self.config_id.auto_send_to_vsdc:
            move.write({
                'vsdc_device_id': self.config_id.vsdc_device_id.id,
            })

        return move
