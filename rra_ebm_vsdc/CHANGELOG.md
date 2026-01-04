# Changelog

All notable changes to the RRA EBM/VSDC Integration module will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [19.0.1.0.0] - 2024-01-XX

### Added
- Initial release for Odoo 19
- Commercial license system with RSA-2048 cryptographic signatures
- Database identity system to prevent license copying
- Multi-VSDC device management
- POS device control with edition-based limits
- Automatic POS to VSDC routing
- Accounting invoice to VSDC integration
- RRA-compliant payload builder (TrnsSalesSaveWrReq format)
- Offline retry queue with exponential backoff
- EBM-style receipt printing with QR codes
- Comprehensive audit logging
- Multi-company support with proper isolation
- Admin UI for license, device, and queue management
- Automatic cron jobs for retry processing and log cleanup
- Complete legal disclaimers and compliance safeguards
- Deployment scripts and comprehensive documentation

### Features by Component

#### Licensing System
- Database-bound licenses prevent unauthorized copying
- Three editions: Starter (1 POS), Standard (configurable), Enterprise (unlimited)
- Maintenance tracking with expiry warnings
- Cryptographic signature validation
- TIN verification

#### VSDC Integration
- Multiple VSDC devices per company
- Device initialization and status monitoring
- Connection testing and health checks
- Proper error handling and retry logic
- Full audit trail of API communications

#### POS Integration
- License enforcement on POS opening
- VSDC device assignment per POS
- Automatic transmission on payment
- Manual send capability
- Receipt printing with RRA data and QR codes

#### Invoice Integration
- Automatic transmission on posting
- Manual send for existing invoices
- RRA receipt data storage
- Transmission status tracking
- Failed transaction queueing

#### Retry System
- Automatic retry every 15 minutes
- Exponential backoff (5min, 10min, 20min, 40min, 80min)
- Maximum 5 retry attempts
- Manual retry capability
- Queue monitoring and management

#### Compliance
- RRA-compliant payload format
- Tax categorization (A/B/C/D/E)
- Proper VAT calculations
- RRA datetime formatting
- Payment type codes
- Receipt type handling

### Security
- Multi-company data isolation
- Row-level security rules
- Direct VSDC connections only
- No centralized data collection
- No SaaS dependencies
- Complete on-premises operation

### Documentation
- Comprehensive README
- Detailed installation guide
- Troubleshooting documentation
- API reference
- Legal notices and disclaimers
- Support information

## [Unreleased]

### Planned Features
- Bulk invoice transmission
- Advanced reporting and analytics
- Stock movement integration
- Credit note handling improvements
- Multi-currency support enhancements
- Custom receipt templates
- Email notification system
- Mobile app integration
- API webhooks for external systems

### Known Issues
- None reported yet

## Support

For issues, feature requests, or support:
- Email: support@example.com
- Documentation: https://docs.example.com/rra-ebm

## License

This module is licensed under the Odoo Proprietary License v1.0 (OPL-1).
See LICENSE file for details.
