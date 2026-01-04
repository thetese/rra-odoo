/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { Order } from "@point_of_sale/app/store/models";

patch(Order.prototype, {
    export_for_printing() {
        const result = super.export_for_printing(...arguments);

        const invoice = this.get_invoice();
        if (invoice && this.pos.config.ebm_enabled) {
            result.rra_rcpt_no = invoice.rra_rcpt_no;
            result.rra_sdc_datetime = invoice.rra_sdc_datetime;
            result.rra_mrc_no = invoice.rra_mrc_no;
            result.rra_rcpt_sign = invoice.rra_rcpt_sign;

            if (invoice.rra_rcpt_no && invoice.rra_rcpt_sign) {
                result.rra_qr_code = this.generateQRCode(invoice);
            }
        }

        return result;
    },

    generateQRCode(invoice) {
        const qrData = `RRA:${invoice.rra_rcpt_no}:${invoice.rra_sdc_datetime}:${invoice.rra_rcpt_sign}`;

        return `https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${encodeURIComponent(qrData)}`;
    },
});
