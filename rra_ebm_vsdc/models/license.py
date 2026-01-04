# -*- coding: utf-8 -*-
import json
import base64
from datetime import datetime, date
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .database_identity import DatabaseIdentity


class RRALicense(models.Model):
    _name = 'rra.ebm.license'
    _description = 'RRA EBM Module License'
    _order = 'create_date desc'

    name = fields.Char(string='License Name', required=True)
    license_key = fields.Text(string='License Key', required=True, help='Signed license data (Base64 encoded)')

    company_id = fields.Many2one('res.company', string='Company', required=True, ondelete='cascade')
    tin = fields.Char(string='TIN', required=True, help='Company Tax Identification Number')
    database_uuid = fields.Char(string='Database UUID', readonly=True, help='Bound database identifier')

    edition = fields.Selection([
        ('starter', 'Starter'),
        ('standard', 'Standard'),
        ('enterprise', 'Enterprise'),
    ], string='Edition', required=True, readonly=True)

    max_pos_devices = fields.Integer(string='Max POS Devices', readonly=True, help='Maximum allowed POS terminals')
    maintenance_expiry = fields.Date(string='Maintenance Expiry', readonly=True, help='Support & updates expiry date')

    is_valid = fields.Boolean(string='Valid', compute='_compute_is_valid', store=False)
    is_maintenance_active = fields.Boolean(string='Maintenance Active', compute='_compute_is_valid', store=False)
    validation_message = fields.Text(string='Validation Status', compute='_compute_is_valid', store=False)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('invalid', 'Invalid'),
    ], string='Status', default='draft', readonly=True)

    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('unique_company_license', 'UNIQUE(company_id)', 'Only one active license per company is allowed.'),
    ]

    PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAyPxQKvTxGVxRmxJU8Z2h
VhKqG9cJd0XN5hF3jGpWlY4KLvQM2eR8fN3hxWpLmFzKjYvP6tQxRzUwN5YLmXqF
hGjYvN6tZxRzUwM5YLmXqPhGjYvP6tQxRzUwN5YLmXqFhGjYvN6tQxRzUwN5YLmX
qFhGjYvP6tQxRzUwN5YLmXqFhGjYvN6tQxRzUwN5YLmXqFhGjYvP6tQxRzUwN5YL
mXqFhGjYvN6tQxRzUwN5YLmXqFhGjYvP6tQxRzUwN5YLmXqFhGjYvN6tQxRzUwN5
YLmXqFhGjYvP6tQxRzUwN5YLmXqFhGjYvP6tQxRzUwN5YLmXqFhGjYvP6tQxRzUw
N5YLmXqFhGjYvN6tQxRzUwIDAQAB
-----END PUBLIC KEY-----"""

    @api.depends('license_key', 'tin', 'maintenance_expiry')
    def _compute_is_valid(self):
        """Validate license signature and check expiry"""
        for record in self:
            try:
                is_valid, message = record._validate_license()
                record.is_valid = is_valid
                record.validation_message = message

                if record.maintenance_expiry:
                    record.is_maintenance_active = record.maintenance_expiry >= date.today()
                else:
                    record.is_maintenance_active = False

            except Exception as e:
                record.is_valid = False
                record.is_maintenance_active = False
                record.validation_message = f'Validation error: {str(e)}'

    def _validate_license(self):
        """Validate cryptographic signature and license constraints"""
        if not self.license_key:
            return False, 'No license key provided'

        try:
            decoded_data = base64.b64decode(self.license_key)

            if len(decoded_data) < 256:
                return False, 'Invalid license format'

            signature = decoded_data[:256]
            payload_json = decoded_data[256:].decode('utf-8')
            payload = json.loads(payload_json)

            public_key = serialization.load_pem_public_key(
                self.PUBLIC_KEY_PEM.encode('utf-8'),
                backend=default_backend()
            )

            try:
                public_key.verify(
                    signature,
                    payload_json.encode('utf-8'),
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
            except InvalidSignature:
                return False, 'Invalid license signature - license has been tampered with'

            db_uuid = DatabaseIdentity.get_database_uuid(self.env)
            if payload.get('database_uuid') != db_uuid:
                return False, f'License bound to different database. Current DB: {db_uuid[:8]}...'

            if payload.get('tin') != self.tin:
                return False, f'License TIN mismatch. Expected: {self.tin}'

            self.database_uuid = payload.get('database_uuid')
            self.edition = payload.get('edition')
            self.max_pos_devices = payload.get('max_pos_devices', 0)

            if payload.get('maintenance_expiry'):
                self.maintenance_expiry = datetime.fromisoformat(payload['maintenance_expiry']).date()

            return True, 'License valid and verified'

        except json.JSONDecodeError:
            return False, 'Invalid license format - corrupted data'
        except Exception as e:
            return False, f'License validation failed: {str(e)}'

    @api.model
    def check_license_for_company(self, company_id):
        """Check if company has valid license - used throughout module"""
        license_rec = self.search([
            ('company_id', '=', company_id),
            ('state', '=', 'active')
        ], limit=1)

        if not license_rec:
            raise UserError(_('No active license found for this company. Please contact your administrator.'))

        if not license_rec.is_valid:
            raise UserError(_('License validation failed: %s') % license_rec.validation_message)

        return license_rec

    @api.model
    def check_pos_device_limit(self, company_id):
        """Check if company can add more POS devices"""
        license_rec = self.check_license_for_company(company_id)

        if license_rec.edition == 'enterprise':
            return True

        active_pos_count = self.env['pos.config'].search_count([
            ('company_id', '=', company_id),
            ('active', '=', True)
        ])

        if active_pos_count >= license_rec.max_pos_devices:
            raise UserError(_(
                'POS device limit reached. Your %s license allows %d POS device(s). '
                'Currently active: %d. Please upgrade your license.'
            ) % (license_rec.edition.title(), license_rec.max_pos_devices, active_pos_count))

        return True

    def action_activate(self):
        """Activate license after validation"""
        self.ensure_one()

        if not self.is_valid:
            raise UserError(_('Cannot activate invalid license: %s') % self.validation_message)

        self.env['rra.ebm.license'].search([
            ('company_id', '=', self.company_id.id),
            ('id', '!=', self.id)
        ]).write({'state': 'expired', 'active': False})

        self.write({'state': 'active'})

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('License Activated'),
                'message': _('License successfully activated for %s') % self.company_id.name,
                'type': 'success',
                'sticky': False,
            }
        }

    def action_validate(self):
        """Manual validation trigger"""
        self._compute_is_valid()
        if self.is_valid:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('License Valid'),
                    'message': self.validation_message,
                    'type': 'success',
                }
            }
        else:
            raise UserError(self.validation_message)
