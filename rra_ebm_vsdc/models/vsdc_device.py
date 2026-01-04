# -*- coding: utf-8 -*-
import json
import logging
import requests
from datetime import datetime

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class VSDCDevice(models.Model):
    _name = 'rra.vsdc.device'
    _description = 'VSDC Device (Virtual Sales Data Controller)'
    _order = 'sequence, name'

    name = fields.Char(string='Device Name', required=True, help='Friendly name for this VSDC device')
    sequence = fields.Integer(string='Sequence', default=10)

    company_id = fields.Many2one('res.company', string='Company', required=True, ondelete='cascade', default=lambda self: self.env.company)
    tin = fields.Char(string='TIN', required=True, help='Tax Identification Number')
    bhf_id = fields.Char(string='Branch ID', required=True, help='RRA Branch ID (bhfId)')
    device_serial = fields.Char(string='Device Serial Number', help='EBM device serial number')

    vsdc_url = fields.Char(string='VSDC Base URL', required=True, help='Local VSDC API endpoint (e.g., http://localhost:8080)')
    timeout = fields.Integer(string='Timeout (seconds)', default=30, help='API request timeout')

    is_initialized = fields.Boolean(string='Initialized', default=False, readonly=True)
    initialization_date = fields.Datetime(string='Initialization Date', readonly=True)
    initialization_response = fields.Text(string='Initialization Response', readonly=True, help='Response from VSDC initialization')

    last_communication = fields.Datetime(string='Last Communication', readonly=True)
    communication_status = fields.Selection([
        ('unknown', 'Unknown'),
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('error', 'Error'),
    ], string='Status', default='unknown', readonly=True)

    active = fields.Boolean(default=True)

    pos_config_ids = fields.One2many('pos.config', 'vsdc_device_id', string='POS Configurations')
    pos_count = fields.Integer(string='POS Count', compute='_compute_pos_count', store=False)

    _sql_constraints = [
        ('unique_tin_bhf_device', 'UNIQUE(tin, bhf_id, device_serial)', 'This TIN/Branch/Device combination already exists.'),
    ]

    @api.depends('pos_config_ids')
    def _compute_pos_count(self):
        for record in self:
            record.pos_count = len(record.pos_config_ids)

    @api.constrains('tin', 'company_id')
    def _check_tin_matches_company(self):
        """Ensure TIN matches company TIN"""
        for record in self:
            if record.company_id.vat and record.tin != record.company_id.vat:
                raise ValidationError(_('TIN must match company VAT number: %s') % record.company_id.vat)

    def _build_api_url(self, endpoint):
        """Build full API URL for VSDC endpoint"""
        self.ensure_one()
        base_url = self.vsdc_url.rstrip('/')
        endpoint = endpoint.lstrip('/')
        return f'{base_url}/{endpoint}'

    def _make_vsdc_request(self, endpoint, payload, method='POST'):
        """Make HTTP request to VSDC API with proper error handling"""
        self.ensure_one()

        url = self._build_api_url(endpoint)

        self.env['rra.ebm.audit.log'].create({
            'vsdc_device_id': self.id,
            'endpoint': endpoint,
            'request_payload': json.dumps(payload, indent=2),
            'timestamp': fields.Datetime.now(),
        })

        try:
            _logger.info(f'VSDC Request to {url}: {json.dumps(payload)}')

            if method == 'POST':
                response = requests.post(
                    url,
                    json=payload,
                    headers={'Content-Type': 'application/json'},
                    timeout=self.timeout
                )
            else:
                response = requests.get(
                    url,
                    params=payload,
                    timeout=self.timeout
                )

            response.raise_for_status()

            result = response.json()
            _logger.info(f'VSDC Response from {url}: {json.dumps(result)}')

            self.write({
                'last_communication': fields.Datetime.now(),
                'communication_status': 'online',
            })

            self.env['rra.ebm.audit.log'].search([
                ('vsdc_device_id', '=', self.id),
                ('endpoint', '=', endpoint),
            ], limit=1, order='id desc').write({
                'response_payload': json.dumps(result, indent=2),
                'success': True,
            })

            return result

        except requests.exceptions.Timeout:
            error_msg = f'VSDC request timeout after {self.timeout}s'
            _logger.error(error_msg)
            self.write({'communication_status': 'offline'})
            self._log_error(endpoint, error_msg)
            raise UserError(_('VSDC device timeout. Please check device connectivity.'))

        except requests.exceptions.ConnectionError:
            error_msg = f'Cannot connect to VSDC at {url}'
            _logger.error(error_msg)
            self.write({'communication_status': 'offline'})
            self._log_error(endpoint, error_msg)
            raise UserError(_('Cannot connect to VSDC device. Please verify the device is running and URL is correct.'))

        except requests.exceptions.HTTPError as e:
            error_msg = f'VSDC HTTP error: {e.response.status_code} - {e.response.text}'
            _logger.error(error_msg)
            self.write({'communication_status': 'error'})
            self._log_error(endpoint, error_msg)
            raise UserError(_('VSDC device returned error: %s') % e.response.text)

        except Exception as e:
            error_msg = f'VSDC request failed: {str(e)}'
            _logger.error(error_msg)
            self.write({'communication_status': 'error'})
            self._log_error(endpoint, error_msg)
            raise UserError(_('VSDC communication error: %s') % str(e))

    def _log_error(self, endpoint, error_message):
        """Log API error to audit trail"""
        self.env['rra.ebm.audit.log'].search([
            ('vsdc_device_id', '=', self.id),
            ('endpoint', '=', endpoint),
        ], limit=1, order='id desc').write({
            'response_payload': error_message,
            'success': False,
        })

    def action_initialize_device(self):
        """Initialize VSDC device with RRA"""
        self.ensure_one()

        self.env['rra.ebm.license'].check_license_for_company(self.company_id.id)

        payload = {
            'tin': self.tin,
            'bhfId': self.bhf_id,
            'dvcSrlNo': self.device_serial or 'VSDC001',
        }

        try:
            result = self._make_vsdc_request('/initializer/selectInitInfo', payload)

            if result.get('resultCd') == '000':
                self.write({
                    'is_initialized': True,
                    'initialization_date': fields.Datetime.now(),
                    'initialization_response': json.dumps(result, indent=2),
                    'communication_status': 'online',
                })

                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Device Initialized'),
                        'message': _('VSDC device successfully initialized with RRA'),
                        'type': 'success',
                    }
                }
            else:
                error_msg = result.get('resultMsg', 'Unknown error')
                raise UserError(_('VSDC initialization failed: %s') % error_msg)

        except Exception as e:
            self.write({
                'is_initialized': False,
                'communication_status': 'error',
            })
            raise

    def action_test_connection(self):
        """Test VSDC device connectivity"""
        self.ensure_one()

        try:
            payload = {
                'tin': self.tin,
                'bhfId': self.bhf_id,
            }

            result = self._make_vsdc_request('/initializer/selectInitInfo', payload, method='POST')

            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Connection Successful'),
                    'message': _('VSDC device is online and responding'),
                    'type': 'success',
                }
            }

        except Exception as e:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Connection Failed'),
                    'message': str(e),
                    'type': 'danger',
                    'sticky': True,
                }
            }

    def send_sales_transaction(self, invoice, payload):
        """Send sales transaction to VSDC"""
        self.ensure_one()

        if not self.is_initialized:
            raise UserError(_('VSDC device not initialized. Please initialize the device first.'))

        try:
            result = self._make_vsdc_request('/trnsSales/saveSales', payload)

            if result.get('resultCd') == '000':
                response_data = result.get('data', {})

                return {
                    'success': True,
                    'rcpt_no': response_data.get('rcptNo'),
                    'internal_data': response_data.get('intrlData'),
                    'rcpt_sign': response_data.get('rcptSign'),
                    'sdc_date_time': response_data.get('sdcDateTime'),
                    'mrc_no': response_data.get('mrcNo'),
                    'result_msg': result.get('resultMsg'),
                }
            else:
                return {
                    'success': False,
                    'error': result.get('resultMsg', 'Unknown error'),
                    'result_code': result.get('resultCd'),
                }

        except Exception as e:
            _logger.error(f'Failed to send sales transaction: {str(e)}')
            return {
                'success': False,
                'error': str(e),
            }
