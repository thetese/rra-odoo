# RRA EBM/VSDC Integration - Installation Guide

## Quick Start Installation

This guide will walk you through installing and configuring the RRA EBM/VSDC Integration module for Odoo 19.

## Prerequisites Checklist

Before installation, ensure you have:

- [ ] Odoo 19.0 installed and running
- [ ] Python 3.10 or higher
- [ ] PostgreSQL 12 or higher
- [ ] RRA-approved VSDC device(s)
- [ ] Valid module license key
- [ ] Company TIN registered with RRA
- [ ] Network access to VSDC device(s)

## Step 1: Install System Dependencies

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install python3-pip python3-dev libpq-dev
```

### CentOS/RHEL
```bash
sudo yum install python3-pip python3-devel postgresql-devel
```

## Step 2: Install Python Dependencies

```bash
pip3 install cryptography requests
```

Or using the requirements file:

```bash
cd rra_ebm_vsdc
pip3 install -r requirements.txt
```

## Step 3: Install the Module

### Method 1: Manual Installation

1. Copy the module to your Odoo addons directory:
```bash
sudo cp -r rra_ebm_vsdc /path/to/odoo/addons/
sudo chown -R odoo:odoo /path/to/odoo/addons/rra_ebm_vsdc
```

2. Restart Odoo:
```bash
sudo systemctl restart odoo
```

3. Update apps list:
```bash
odoo-bin -c /etc/odoo/odoo.conf -u all --stop-after-init
```

### Method 2: Docker Installation

1. Add to your Odoo Docker setup:
```dockerfile
COPY rra_ebm_vsdc /mnt/extra-addons/rra_ebm_vsdc
RUN pip3 install -r /mnt/extra-addons/rra_ebm_vsdc/requirements.txt
```

2. Rebuild and restart:
```bash
docker-compose build
docker-compose up -d
```

## Step 4: Install Module in Odoo

1. Log into Odoo as Administrator
2. Navigate to **Apps**
3. Click **Update Apps List**
4. Search for "RRA EBM"
5. Click **Install**

The module will:
- Create necessary database tables
- Generate database UUID
- Install security rules
- Set up cron jobs

## Step 5: Upload License

1. Navigate to **RRA EBM > Configuration > Licenses**
2. Click **Create**
3. Fill in:
   - **Name**: Your company name
   - **Company**: Select your company
   - **TIN**: Your company TIN (must match company VAT)
   - **License Key**: Paste your license key
4. Click **Validate License**
5. If valid, click **Activate**

### License Validation

The license will be validated against:
- Database UUID
- Company TIN
- Cryptographic signature

If validation fails, contact support with your:
- Database UUID (shown in license form)
- Company TIN
- Error message

## Step 6: Configure VSDC Devices

1. Navigate to **RRA EBM > Configuration > VSDC Devices**
2. Click **Create**
3. Fill in:
   - **Name**: Friendly name (e.g., "Main Store VSDC")
   - **Company**: Your company
   - **TIN**: Your company TIN
   - **Branch ID**: Your RRA branch ID (bhfId)
   - **Device Serial**: Your EBM device serial number
   - **VSDC URL**: Local VSDC endpoint (e.g., http://localhost:8080)
   - **Timeout**: 30 seconds (default)
4. Click **Save**
5. Click **Initialize Device**

### VSDC Connection Testing

After initialization:
1. Click **Test Connection** button
2. Verify "Connection Successful" message
3. Check **Status** field shows "Online"

### Troubleshooting VSDC Connection

If connection fails:
```bash
# Test VSDC manually
curl -X POST http://localhost:8080/initializer/selectInitInfo \
  -H "Content-Type: application/json" \
  -d '{"tin":"YOUR_TIN","bhfId":"YOUR_BRANCH_ID","dvcSrlNo":"YOUR_SERIAL"}'
```

Common issues:
- **Connection Refused**: VSDC service not running
- **Timeout**: Check firewall rules
- **Invalid Response**: Verify TIN/Branch ID

## Step 7: Configure Point of Sale

1. Navigate to **Point of Sale > Configuration > Point of Sale**
2. Edit your POS configuration (or create new)
3. Scroll to **RRA EBM Integration** section
4. Enable **EBM Enabled**
5. Select **VSDC Device** from dropdown
6. Enable **Auto Send to VSDC**
7. Click **Save**

### POS Device Limits

Your license edition determines POS limits:
- **Starter**: 1 POS terminal
- **Standard**: Configurable
- **Enterprise**: Unlimited

If you reach the limit, you'll see:
```
Error: POS device limit reached. Your Starter license allows 1 POS device(s).
```

## Step 8: Test the Integration

### Test POS Transaction

1. Open POS session
2. Add products to cart
3. Process payment
4. Complete order
5. Verify:
   - Receipt includes RRA receipt number
   - Receipt has QR code
   - No error messages

### Test Manual Invoice

1. Navigate to **Accounting > Customers > Invoices**
2. Create new invoice
3. Add invoice lines
4. Post invoice
5. Verify **RRA EBM** tab shows:
   - Transmission Status: "Sent"
   - RRA Receipt No: Populated
   - Receipt Signature: Populated

### Check Audit Logs

1. Navigate to **RRA EBM > Operations > Audit Logs**
2. Verify entries for recent transactions
3. Check **Success** field is True
4. Review request/response payloads

## Step 9: Configure Automatic Retry

The retry queue runs automatically every 15 minutes.

To manually process retry queue:
1. Navigate to **RRA EBM > Operations > Retry Queue**
2. Select pending items
3. Click **Retry Now**

## Step 10: Production Deployment Checklist

Before going live:

- [ ] License activated and valid
- [ ] All VSDC devices initialized
- [ ] All POS terminals configured
- [ ] Test transactions successful
- [ ] Receipt printing verified
- [ ] Audit logs working
- [ ] Retry queue functional
- [ ] Backup procedures in place
- [ ] Staff trained on system

## Backup & Recovery

### Database Backup

```bash
pg_dump -U odoo -F c odoo_db > backup_$(date +%Y%m%d).dump
```

### Module Backup

```bash
tar -czf rra_ebm_backup_$(date +%Y%m%d).tar.gz /path/to/odoo/addons/rra_ebm_vsdc
```

### License Backup

Save your license key securely offline. Without it, you cannot:
- Reinstall module
- Restore to new database
- Add new POS terminals

## Multi-Company Setup

For multi-company installations:

1. Create separate license for each company
2. Register VSDC devices per company
3. Ensure proper company context when configuring POS
4. Verify data isolation between companies

## Upgrade Procedure

When upgrading:

```bash
# Backup first
pg_dump -U odoo -F c odoo_db > backup_before_upgrade.dump

# Stop Odoo
sudo systemctl stop odoo

# Replace module files
sudo cp -r rra_ebm_vsdc_new/* /path/to/odoo/addons/rra_ebm_vsdc/

# Update module
odoo-bin -c /etc/odoo/odoo.conf -u rra_ebm_vsdc --stop-after-init

# Restart Odoo
sudo systemctl start odoo
```

## Common Issues & Solutions

### Issue: Database UUID Changed

**Symptom**: License validation fails after database restore

**Solution**: Contact support for license reissue

### Issue: VSDC Offline

**Symptom**: All transmissions fail

**Solution**:
1. Check VSDC device status
2. Verify network connectivity
3. Review retry queue
4. Transactions will auto-retry when VSDC comes back online

### Issue: POS Limit Exceeded

**Symptom**: Cannot activate new POS

**Solution**:
1. Check current active POS count
2. Deactivate unused POS terminals
3. Or upgrade license edition

### Issue: Receipt Missing RRA Data

**Symptom**: Receipts print without RRA information

**Solution**:
1. Verify POS has "EBM Enabled"
2. Check VSDC device assigned
3. Verify invoice posted successfully
4. Check transmission status on invoice

## Security Best Practices

1. **License Security**
   - Store license key securely
   - Never share license keys
   - Use different licenses per database

2. **VSDC Security**
   - Use local VSDC URLs only
   - Restrict network access to VSDC
   - Monitor VSDC device access

3. **User Access**
   - Assign appropriate RRA EBM roles
   - Limit Admin access
   - Regular access reviews

4. **Audit Trail**
   - Regular audit log reviews
   - Monitor failed transmissions
   - Keep logs for compliance period

## Support Resources

### Documentation
- Module README: `rra_ebm_vsdc/README.md`
- RRA Guidelines: Rwanda Revenue Authority website

### Support Channels
- Email: support@example.com
- Phone: +250 XXX XXX XXX
- Business Hours: Monday-Friday, 8AM-6PM EAT

### License Support
- Sales: sales@example.com
- License Issues: licensing@example.com

## Next Steps

After successful installation:

1. Train staff on POS operations
2. Establish daily reconciliation procedures
3. Set up regular backup schedule
4. Monitor retry queue daily
5. Review audit logs weekly
6. Plan for license renewal before expiry

---

**Installation Complete!**

Your Odoo system is now integrated with RRA EBM/VSDC. All sales transactions will be automatically transmitted to RRA with full compliance.
