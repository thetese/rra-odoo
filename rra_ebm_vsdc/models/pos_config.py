# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class PosConfig(models.Model):
    _inherit = 'pos.config'

    vsdc_device_id = fields.Many2one(
        'rra.vsdc.device',
        string='VSDC Device',
        help='Assigned VSDC device for RRA EBM compliance',
        domain="[('company_id', '=', company_id)]"
    )

    ebm_enabled = fields.Boolean(
        string='EBM Enabled',
        default=True,
        help='Enable RRA EBM integration for this POS'
    )

    auto_send_to_vsdc = fields.Boolean(
        string='Auto Send to VSDC',
        default=True,
        help='Automatically send sales to VSDC on payment validation'
    )

    @api.constrains('active')
    def _check_pos_license_limit(self):
        """Enforce POS device limits based on license"""
        for record in self:
            if record.active:
                try:
                    self.env['rra.ebm.license'].check_pos_device_limit(record.company_id.id)
                except UserError as e:
                    raise ValidationError(str(e))

    def open_ui(self):
        """Override to check license before opening POS"""
        self.ensure_one()

        if self.ebm_enabled:
            license_rec = self.env['rra.ebm.license'].check_license_for_company(self.company_id.id)

            if not license_rec.is_maintenance_active:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Maintenance Expired'),
                        'message': _('Your license maintenance has expired. The module will continue to work, but updates and support are disabled.'),
                        'type': 'warning',
                        'sticky': True,
                    }
                }

        return super(PosConfig, self).open_ui()

    def _validate_vsdc_configuration(self):
        """Validate VSDC device is properly configured"""
        self.ensure_one()

        if not self.ebm_enabled:
            return True

        if not self.vsdc_device_id:
            raise UserError(_('No VSDC device assigned to POS "%s". Please configure VSDC device in POS settings.') % self.name)

        if not self.vsdc_device_id.is_initialized:
            raise UserError(_('VSDC device "%s" is not initialized. Please initialize the device before use.') % self.vsdc_device_id.name)

        return True


class PosSession(models.Model):
    _inherit = 'pos.session'

    def open_frontend_cb(self):
        """Check license before opening POS session"""
        if self.config_id.ebm_enabled:
            self.env['rra.ebm.license'].check_license_for_company(self.company_id.id)
            self.config_id._validate_vsdc_configuration()

        return super(PosSession, self).open_frontend_cb()
