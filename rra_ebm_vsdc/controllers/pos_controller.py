# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class POSController(http.Controller):

    @http.route('/pos/check_license', type='json', auth='user')
    def check_license(self, config_id):
        """Check license status for POS session"""
        try:
            pos_config = request.env['pos.config'].browse(config_id)

            if not pos_config.ebm_enabled:
                return {'valid': True, 'message': 'EBM not enabled'}

            license_rec = request.env['rra.ebm.license'].check_license_for_company(
                pos_config.company_id.id
            )

            return {
                'valid': True,
                'edition': license_rec.edition,
                'maintenance_active': license_rec.is_maintenance_active,
                'max_pos_devices': license_rec.max_pos_devices,
            }

        except Exception as e:
            return {
                'valid': False,
                'error': str(e),
            }

    @http.route('/pos/vsdc_status', type='json', auth='user')
    def vsdc_status(self, config_id):
        """Get VSDC device status for POS"""
        try:
            pos_config = request.env['pos.config'].browse(config_id)

            if not pos_config.vsdc_device_id:
                return {'status': 'not_configured'}

            vsdc_device = pos_config.vsdc_device_id

            return {
                'status': 'configured',
                'device_name': vsdc_device.name,
                'is_initialized': vsdc_device.is_initialized,
                'communication_status': vsdc_device.communication_status,
            }

        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
            }
