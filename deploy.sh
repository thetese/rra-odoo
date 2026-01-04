#!/bin/bash

###############################################################################
# RRA EBM/VSDC Integration - One-Click Deployment Script
###############################################################################

set -e

echo "=========================================="
echo "RRA EBM/VSDC Integration - Deployment"
echo "=========================================="
echo ""

# Configuration
MODULE_NAME="rra_ebm_vsdc"
ODOO_ADDONS_PATH="/usr/lib/python3/dist-packages/odoo/addons"
ODOO_CUSTOM_ADDONS="/opt/odoo/custom/addons"
ODOO_SERVICE="odoo"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Helper functions
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    print_error "Please run as root (use sudo)"
    exit 1
fi

# Step 1: Check prerequisites
echo "Step 1: Checking prerequisites..."

if ! command -v python3 &> /dev/null; then
    print_error "Python 3 not found"
    exit 1
fi
print_success "Python 3 found"

if ! command -v pip3 &> /dev/null; then
    print_error "pip3 not found. Installing..."
    apt-get update
    apt-get install -y python3-pip
fi
print_success "pip3 found"

if ! systemctl is-active --quiet $ODOO_SERVICE; then
    print_warning "Odoo service not running"
else
    print_success "Odoo service is running"
fi

# Step 2: Install Python dependencies
echo ""
echo "Step 2: Installing Python dependencies..."
pip3 install cryptography requests || {
    print_error "Failed to install Python dependencies"
    exit 1
}
print_success "Python dependencies installed"

# Step 3: Determine Odoo addons path
echo ""
echo "Step 3: Determining Odoo addons path..."

if [ -d "$ODOO_CUSTOM_ADDONS" ]; then
    ADDONS_PATH="$ODOO_CUSTOM_ADDONS"
elif [ -d "$ODOO_ADDONS_PATH" ]; then
    ADDONS_PATH="$ODOO_ADDONS_PATH"
else
    print_error "Could not find Odoo addons path"
    echo "Please specify the path manually:"
    read -p "Odoo addons path: " ADDONS_PATH
fi

print_success "Using addons path: $ADDONS_PATH"

# Step 4: Copy module files
echo ""
echo "Step 4: Copying module files..."

if [ ! -d "$MODULE_NAME" ]; then
    print_error "Module directory '$MODULE_NAME' not found"
    print_error "Please run this script from the directory containing the module"
    exit 1
fi

cp -r "$MODULE_NAME" "$ADDONS_PATH/" || {
    print_error "Failed to copy module files"
    exit 1
}

chown -R odoo:odoo "$ADDONS_PATH/$MODULE_NAME" 2>/dev/null || true
print_success "Module files copied"

# Step 5: Restart Odoo
echo ""
echo "Step 5: Restarting Odoo service..."

systemctl restart $ODOO_SERVICE || {
    print_warning "Could not restart Odoo service"
    print_warning "Please restart manually"
}

sleep 3

if systemctl is-active --quiet $ODOO_SERVICE; then
    print_success "Odoo service restarted successfully"
else
    print_error "Odoo service failed to start"
    print_error "Check logs: journalctl -u $ODOO_SERVICE -n 50"
    exit 1
fi

# Step 6: Verify installation
echo ""
echo "Step 6: Verifying installation..."

if [ -f "$ADDONS_PATH/$MODULE_NAME/__manifest__.py" ]; then
    print_success "Module manifest found"
else
    print_error "Module manifest not found"
    exit 1
fi

if [ -d "$ADDONS_PATH/$MODULE_NAME/models" ]; then
    print_success "Module models directory found"
else
    print_error "Module models directory not found"
    exit 1
fi

# Completion
echo ""
echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Log into Odoo as Administrator"
echo "2. Go to Apps > Update Apps List"
echo "3. Search for 'RRA EBM'"
echo "4. Click Install"
echo "5. Upload your license key"
echo "6. Configure VSDC devices"
echo ""
echo "For detailed configuration, see: INSTALL.md"
echo ""
print_success "Deployment successful!"
