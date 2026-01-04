# RRA EBM/VSDC Integration for Odoo 19

## Overview

Commercial-grade integration module connecting Odoo 19 with Rwanda Revenue Authority (RRA) Electronic Billing Machine (EBM) systems through Virtual Sales Data Controller (VSDC) devices.

## Features

### Core Functionality
- **Multi-POS VSDC Support**: Support multiple POS terminals and VSDC devices
- **Automatic Transmission**: Auto-send sales data to RRA on invoice posting
- **Offline Resilience**: Retry queue with exponential backoff
- **RRA Compliance**: Generate compliant receipts with QR codes
- **License Protection**: Cryptographically signed commercial licensing
- **Complete Audit Trail**: Full logging of all VSDC communications

### Technical Features
- Database-bound licensing system
- Multi-company support with proper isolation
- POS device limiting based on license edition
- Intelligent POS to VSDC routing
- RRA-compliant payload builder
- Automatic retry for failed transmissions
- EBM-style receipt printing with QR codes

## Installation

### Prerequisites
- Odoo 19.0
- Python 3.10+
- PostgreSQL 12+
- RRA-approved VSDC device(s)
- Valid module license

### Installation Steps

1. **Copy Module to Addons Directory**
```bash
cp -r rra_ebm_vsdc /path/to/odoo/addons/
```

2. **Install Python Dependencies**
```bash
pip install cryptography requests
```

3. **Update Odoo Apps List**
```bash
odoo-bin -c odoo.conf -u all --stop-after-init
```

4. **Install Module**
- Log into Odoo
- Go to Apps
- Search for "RRA EBM"
- Click Install

5. **Configure License**
- Go to RRA EBM > Configuration > Licenses
- Create new license
- Paste your license key
- Click "Activate"

6. **Register VSDC Devices**
- Go to RRA EBM > Configuration > VSDC Devices
- Create new device
- Enter TIN, Branch ID, Device Serial, and VSDC URL
- Click "Initialize Device"

7. **Configure POS**
- Go to Point of Sale > Configuration > Point of Sale
- Edit your POS configuration
- Enable "EBM Enabled"
- Select VSDC Device
- Enable "Auto Send to VSDC"

## Configuration

### License Configuration

Licenses are bound to:
- Company TIN
- Database UUID
- Edition (Starter/Standard/Enterprise)
- Maximum POS devices
- Maintenance expiry date

### VSDC Device Configuration

Each VSDC device requires:
- Device name (friendly identifier)
- Company
- TIN (must match company VAT)
- Branch ID (bhfId from RRA)
- Device serial number
- VSDC base URL (e.g., http://localhost:8080)

### POS Configuration

For each POS terminal:
- Enable EBM integration
- Select assigned VSDC device
- Enable auto-send to VSDC

## Usage

### Normal Operation

1. **POS Sales**: Sales are automatically transmitted to VSDC on payment
2. **Invoice Posting**: Customer invoices are sent to VSDC when posted
3. **Offline Mode**: Failed transmissions are queued for automatic retry
4. **Receipt Printing**: RRA-compliant receipts with QR codes are printed

### Manual Operations

- **Manual Send**: Use "Send to VSDC" button on invoices
- **Retry Queue**: Monitor and manually retry from RRA EBM > Operations > Retry Queue
- **Audit Logs**: View all VSDC communications in RRA EBM > Operations > Audit Logs

## License Editions

### Starter Edition
- 1 POS terminal
- Unlimited VSDC devices
- All compliance features
- Basic support

### Standard Edition
- Configurable POS terminals
- Unlimited VSDC devices
- All compliance features
- Priority support

### Enterprise Edition
- Unlimited POS terminals
- Unlimited VSDC devices
- All compliance features
- Premium support

## Security

### License Security
- RSA-2048 cryptographic signatures
- Database UUID binding
- TIN verification
- Tamper detection

### Data Security
- Multi-company isolation
- Row-level security rules
- Encrypted communications
- No shared VSDC devices
- No centralized data collection

### Compliance Security
- Direct VSDC connections only
- No SaaS dependencies
- On-premises operation
- Complete audit trail

## Troubleshooting

### VSDC Connection Issues
```
Error: Cannot connect to VSDC device
Solution:
1. Verify VSDC is running
2. Check VSDC URL is correct
3. Ensure firewall allows connection
4. Test with "Test Connection" button
```

### License Validation Errors
```
Error: License bound to different database
Solution:
This license is for a different database. Contact support for new license.
```

### POS Device Limit Reached
```
Error: POS device limit reached
Solution:
Upgrade your license edition or deactivate unused POS terminals.
```

### Transmission Failures
```
Error: VSDC transmission failed
Solution:
1. Check VSDC device status
2. Verify device is initialized
3. Review error in Retry Queue
4. Check Audit Logs for details
```

## API Reference

### VSDC Endpoints Used

- `/initializer/selectInitInfo` - Device initialization
- `/trnsSales/saveSales` - Sales transaction submission

### RRA Payload Format

Complies with TrnsSalesSaveWrReq specification:
- Tax categorization (A/B/C/D/E)
- Proper VAT calculation
- RRA datetime format
- Item-level details
- Payment type codes

## Maintenance

### Cron Jobs

- **Retry Queue Processing**: Every 15 minutes
- **Audit Log Cleanup**: Weekly (90-day retention)

### Database Maintenance

```sql
-- Clean old audit logs manually
DELETE FROM rra_ebm_audit_log WHERE timestamp < NOW() - INTERVAL '90 days';
```

## Legal & Compliance

### IMPORTANT LEGAL NOTICE

**This module is NOT an EBM device.** It integrates with RRA-approved VSDC devices.

### Requirements
- Valid RRA authorization
- RRA-approved VSDC devices
- Proper business registration
- Company-specific TIN usage

### Safeguards
- No centralized RRA access
- No SaaS dependency
- No shared TINs
- No RRA impersonation
- Direct VSDC connections only

### Liability

Users are solely responsible for RRA compliance. Module providers assume no liability for misuse, non-compliance, or unauthorized deployment.

## Support

### License & Sales
Email: sales@example.com

### Technical Support
Email: support@example.com
Phone: +250 XXX XXX XXX

### Documentation
https://docs.example.com/rra-ebm

## Changelog

### Version 19.0.1.0.0
- Initial release
- Multi-POS VSDC support
- License-based device limiting
- Automatic retry queue
- RRA-compliant receipts
- Complete audit trail
- Odoo 19 compatibility

## Credits

Developed by: [Your Company Name]
License: OPL-1 (Odoo Proprietary License)
Price: $999 USD

---

Copyright © 2024. All Rights Reserved.
