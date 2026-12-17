# RRA EBM/VSDC Integration for Odoo 19 (ra_ebm_vsdc)

A production Odoo 19 module integrating **Accounting**, **Sales**, and **Point of Sale** with the **Rwanda Revenue Authority (RRA) Electronic Billing Machine (EBM)** system via on-premises Virtual Sales Data Controller (VSDC) devices.

## Key Engineering Highlights
- **Offline-First Resilience:** Automatic retry queue with exponential backoff (cron) ensuring invoices and POS receipts never drop during local network outages.
- **Cryptographic Verification:** RSA-2048 database-UUID-bound licensing (cryptography) and authenticated VSDC transaction signing (TrnsSalesSaveWrReq).
- **Auditability & Multi-Device Control:** Multi-VSDC device management, RRA QR-code QWeb receipt templates, and 90-day immutable transmission audit logs.

## Tech Stack
Python · Odoo 19 (ase, ccount, sale, point_of_sale) · XML/QWeb · Odoo POS JavaScript · cryptography · equests

## Documentation
- Module overview: [ra_ebm_vsdc/README.md](./rra_ebm_vsdc/README.md)
- Architecture & summary: [PROJECT_SUMMARY.md](./PROJECT_SUMMARY.md)
- Installation & quickstart: [INSTALL.md](./INSTALL.md) · [QUICKSTART.md](./QUICKSTART.md)