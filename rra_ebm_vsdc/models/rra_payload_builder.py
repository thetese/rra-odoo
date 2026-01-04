# -*- coding: utf-8 -*-
from datetime import datetime
from odoo import api, models, _
from odoo.exceptions import UserError


class RRAPayloadBuilder(models.AbstractModel):
    _name = 'rra.payload.builder'
    _description = 'RRA Payload Builder for VSDC Compliance'

    @api.model
    def build_sales_payload(self, invoice, vsdc_device):
        """Build RRA-compliant sales payload (TrnsSalesSaveWrReq)"""

        if invoice.state != 'posted':
            raise UserError(_('Only posted invoices can be sent to VSDC'))

        items = self._build_item_list(invoice)
        totals = self._calculate_totals(invoice)

        sale_type = self._determine_sale_type(invoice)
        payment_type = self._determine_payment_type(invoice)

        payload = {
            'tin': vsdc_device.tin,
            'bhfId': vsdc_device.bhf_id,
            'invcNo': self._format_invoice_number(invoice.name),
            'orgInvcNo': 0,
            'custTin': self._get_customer_tin(invoice.partner_id),
            'custNm': invoice.partner_id.name or 'Cash Customer',
            'salesTyCd': sale_type,
            'rcptTyCd': self._get_receipt_type(invoice),
            'pmtTyCd': payment_type,
            'salesSttsCd': '02',
            'cfmDt': self._format_rra_datetime(invoice.invoice_date or fields.Date.today()),
            'salesDt': self._format_rra_datetime(invoice.invoice_date or fields.Date.today()),
            'stockRlsDt': None,
            'cnclReqDt': None,
            'cnclDt': None,
            'rfdDt': None,
            'rfdRsnCd': None,
            'totItemCnt': len(items),
            'taxblAmtA': round(totals['taxable_a'], 2),
            'taxblAmtB': round(totals['taxable_b'], 2),
            'taxblAmtC': round(totals['taxable_c'], 2),
            'taxblAmtD': round(totals['taxable_d'], 2),
            'taxblAmtE': round(totals['taxable_e'], 2),
            'taxRtA': 18,
            'taxRtB': 0,
            'taxRtC': 0,
            'taxRtD': 0,
            'taxRtE': 0,
            'taxAmtA': round(totals['tax_a'], 2),
            'taxAmtB': round(totals['tax_b'], 2),
            'taxAmtC': round(totals['tax_c'], 2),
            'taxAmtD': round(totals['tax_d'], 2),
            'taxAmtE': round(totals['tax_e'], 2),
            'totTaxblAmt': round(totals['total_taxable'], 2),
            'totTaxAmt': round(totals['total_tax'], 2),
            'totAmt': round(totals['total_amount'], 2),
            'prchrAcptcYn': 'N',
            'remark': invoice.narration or '',
            'regrNm': self.env.user.name,
            'regrId': str(self.env.user.id),
            'modrNm': self.env.user.name,
            'modrId': str(self.env.user.id),
            'itemList': items,
        }

        return payload

    def _build_item_list(self, invoice):
        """Build item list from invoice lines"""
        items = []
        seq = 1

        for line in invoice.invoice_line_ids.filtered(lambda l: not l.display_type):
            tax_type = self._get_tax_type(line)

            item = {
                'itemSeq': seq,
                'itemCd': line.product_id.default_code or str(line.product_id.id),
                'itemClsCd': self._get_item_class_code(line.product_id),
                'itemNm': line.name or line.product_id.name,
                'bcd': None,
                'pkgUnitCd': 'NT',
                'pkg': 1,
                'qtyUnitCd': 'U',
                'qty': line.quantity,
                'prc': round(line.price_unit, 2),
                'splyAmt': round(line.price_subtotal, 2),
                'dcRt': line.discount,
                'dcAmt': round(line.price_unit * line.quantity * line.discount / 100, 2) if line.discount else 0,
                'taxTyCd': tax_type,
                'taxblAmt': round(line.price_subtotal, 2),
                'taxAmt': round(line.price_total - line.price_subtotal, 2),
                'totAmt': round(line.price_total, 2),
            }

            items.append(item)
            seq += 1

        return items

    def _calculate_totals(self, invoice):
        """Calculate tax totals by category"""
        totals = {
            'taxable_a': 0.0,
            'taxable_b': 0.0,
            'taxable_c': 0.0,
            'taxable_d': 0.0,
            'taxable_e': 0.0,
            'tax_a': 0.0,
            'tax_b': 0.0,
            'tax_c': 0.0,
            'tax_d': 0.0,
            'tax_e': 0.0,
            'total_taxable': 0.0,
            'total_tax': 0.0,
            'total_amount': 0.0,
        }

        for line in invoice.invoice_line_ids.filtered(lambda l: not l.display_type):
            tax_type = self._get_tax_type(line)

            if tax_type == 'A':
                totals['taxable_a'] += line.price_subtotal
                totals['tax_a'] += line.price_total - line.price_subtotal
            elif tax_type == 'B':
                totals['taxable_b'] += line.price_subtotal
                totals['tax_b'] += line.price_total - line.price_subtotal
            elif tax_type == 'C':
                totals['taxable_c'] += line.price_subtotal
                totals['tax_c'] += line.price_total - line.price_subtotal
            elif tax_type == 'D':
                totals['taxable_d'] += line.price_subtotal
                totals['tax_d'] += line.price_total - line.price_subtotal
            elif tax_type == 'E':
                totals['taxable_e'] += line.price_subtotal
                totals['tax_e'] += line.price_total - line.price_subtotal

            totals['total_taxable'] += line.price_subtotal
            totals['total_tax'] += line.price_total - line.price_subtotal
            totals['total_amount'] += line.price_total

        return totals

    def _get_tax_type(self, line):
        """Determine RRA tax type (A=18%, B=0%, C=Exempt, D=Special, E=Luxury)"""
        if not line.tax_ids:
            return 'B'

        tax = line.tax_ids[0]

        if tax.amount == 18:
            return 'A'
        elif tax.amount == 0:
            return 'B'
        else:
            return 'A'

    def _get_item_class_code(self, product):
        """Get RRA item classification code"""
        return product.categ_id.name[:20] if product.categ_id else 'GENERAL'

    def _determine_sale_type(self, invoice):
        """Determine sale type code (N=Normal, P=Proforma, T=Training)"""
        return 'N'

    def _determine_payment_type(self, invoice):
        """Determine payment type (01=Cash, 02=Card, 03=Credit, 04=Mobile, 05=Other)"""
        if invoice.pos_order_ids:
            pos_order = invoice.pos_order_ids[0]
            if pos_order.payment_ids:
                payment = pos_order.payment_ids[0]
                if 'cash' in payment.payment_method_id.name.lower():
                    return '01'
                elif 'card' in payment.payment_method_id.name.lower():
                    return '02'
                elif 'mobile' in payment.payment_method_id.name.lower():
                    return '04'

        if invoice.payment_state == 'paid':
            return '01'
        else:
            return '03'

    def _get_receipt_type(self, invoice):
        """Get receipt type code (S=Sales, R=Refund, P=Proforma)"""
        if invoice.move_type == 'out_refund':
            return 'R'
        return 'S'

    def _get_customer_tin(self, partner):
        """Get customer TIN if available"""
        return partner.vat if partner.vat else None

    def _format_invoice_number(self, name):
        """Format invoice number for RRA (remove special characters)"""
        return ''.join(filter(str.isalnum, name))

    def _format_rra_datetime(self, dt):
        """Format datetime to RRA format (YYYYMMDDHHmmss)"""
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt)

        if hasattr(dt, 'hour'):
            return dt.strftime('%Y%m%d%H%M%S')
        else:
            return datetime.combine(dt, datetime.min.time()).strftime('%Y%m%d%H%M%S')
