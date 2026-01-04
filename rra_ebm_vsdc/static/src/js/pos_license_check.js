/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/store/pos_store";
import { ErrorPopup } from "@point_of_sale/app/errors/popups/error_popup";

patch(PosStore.prototype, {
    async setup() {
        await super.setup(...arguments);
        await this.checkLicense();
    },

    async checkLicense() {
        if (!this.config.ebm_enabled) {
            return;
        }

        try {
            const result = await this.env.services.rpc({
                route: '/pos/check_license',
                params: {
                    config_id: this.config.id,
                },
            });

            if (!result.valid) {
                await this.env.services.popup.add(ErrorPopup, {
                    title: 'License Error',
                    body: result.error || 'Invalid license. Please contact your administrator.',
                });
                throw new Error('Invalid RRA EBM license');
            }

            if (!result.maintenance_active) {
                this.env.services.notification.add(
                    'Your maintenance has expired. The module will continue to work, but updates are disabled.',
                    {
                        type: 'warning',
                        sticky: true,
                    }
                );
            }

        } catch (error) {
            console.error('License check failed:', error);
            await this.env.services.popup.add(ErrorPopup, {
                title: 'License Check Failed',
                body: error.message || 'Unable to validate license',
            });
            throw error;
        }
    },

    async checkVSDCStatus() {
        if (!this.config.ebm_enabled) {
            return;
        }

        try {
            const result = await this.env.services.rpc({
                route: '/pos/vsdc_status',
                params: {
                    config_id: this.config.id,
                },
            });

            if (result.status === 'not_configured') {
                this.env.services.notification.add(
                    'VSDC device not configured for this POS',
                    {
                        type: 'warning',
                    }
                );
            } else if (!result.is_initialized) {
                this.env.services.notification.add(
                    'VSDC device not initialized. Please initialize the device.',
                    {
                        type: 'danger',
                        sticky: true,
                    }
                );
            }

        } catch (error) {
            console.error('VSDC status check failed:', error);
        }
    },
});
