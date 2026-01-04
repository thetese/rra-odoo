# RRA EBM/VSDC Integration - Quick Start Guide

Get up and running with RRA EBM integration in 10 minutes.

## Prerequisites

- Odoo 19 installed and running
- RRA-approved VSDC device operational
- Valid license key (contact sales)
- Company TIN registered with RRA

## Installation (5 minutes)

### Option 1: One-Click Deployment

```bash
sudo bash deploy.sh
```

### Option 2: Manual Installation

```bash
# Install dependencies
pip3 install cryptography requests

# Copy module
sudo cp -r rra_ebm_vsdc /path/to/odoo/addons/

# Restart Odoo
sudo systemctl restart odoo
```

## Configuration (5 minutes)

### Step 1: Install Module in Odoo (1 min)

1. Log into Odoo as Administrator
2. Go to **Apps** → **Update Apps List**
3. Search "RRA EBM"
4. Click **Install**

### Step 2: Upload License (1 min)

1. Go to **RRA EBM** → **Configuration** → **Licenses**
2. Click **Create**
3. Enter:
   - Name: Your Company
   - Company: Select company
   - TIN: Your TIN
   - License Key: Paste license
4. Click **Validate** → **Activate**

### Step 3: Configure VSDC Device (2 min)

1. Go to **RRA EBM** → **Configuration** → **VSDC Devices**
2. Click **Create**
3. Enter:
   - Name: Main Store VSDC
   - TIN: Your TIN
   - Branch ID: From RRA
   - Device Serial: Your device serial
   - VSDC URL: http://localhost:8080
4. Click **Save** → **Initialize Device**

### Step 4: Configure POS (1 min)

1. Go to **Point of Sale** → **Configuration** → **Point of Sale**
2. Edit your POS
3. In **RRA EBM Integration** section:
   - Enable "EBM Enabled"
   - Select VSDC Device
   - Enable "Auto Send to VSDC"
4. Click **Save**

## First Transaction

1. Open POS session
2. Add products
3. Process payment
4. Check receipt has:
   - RRA Receipt Number
   - QR Code
   - Receipt Signature

## Verify Success

Go to **RRA EBM** → **Operations** → **Audit Logs**

You should see successful transmission entries.

## Troubleshooting

### License Invalid
- Check database UUID matches license
- Verify TIN is correct
- Contact support for reissue

### VSDC Connection Failed
```bash
# Test VSDC manually
curl http://localhost:8080/initializer/selectInitInfo
```

### Receipt Missing RRA Data
1. Check POS has EBM enabled
2. Verify VSDC device assigned
3. Check invoice transmission status

## Support

- Documentation: See README.md and INSTALL.md
- Email: support@example.com
- Phone: +250 XXX XXX XXX

## Next Steps

1. Train staff on POS operations
2. Set up daily reconciliation
3. Schedule regular backups
4. Monitor retry queue
5. Review audit logs weekly

---

You're now RRA compliant! All sales will automatically transmit to RRA.
