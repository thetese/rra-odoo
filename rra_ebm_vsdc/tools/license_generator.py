#!/usr/bin/env python3
"""
License Generator for RRA EBM/VSDC Integration Module

This tool generates cryptographically signed license keys for the RRA EBM module.
Only authorized license vendors should use this tool.

Usage:
    python license_generator.py --tin TIN --db-uuid UUID --edition EDITION --max-pos N --expiry DATE

Example:
    python license_generator.py --tin 123456789 --db-uuid "550e8400-e29b-41d4-a716-446655440000" --edition enterprise --max-pos 10 --expiry 2025-12-31
"""

import argparse
import json
import base64
from datetime import datetime
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend


def generate_key_pair():
    """Generate RSA key pair for license signing"""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    public_key = private_key.public_key()

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    return private_pem, public_pem


def sign_license(private_key_pem, license_data):
    """Sign license data with private key"""
    private_key = serialization.load_pem_private_key(
        private_key_pem,
        password=None,
        backend=default_backend()
    )

    payload_json = json.dumps(license_data, indent=2)
    payload_bytes = payload_json.encode('utf-8')

    signature = private_key.sign(
        payload_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    signed_data = signature + payload_bytes

    license_key = base64.b64encode(signed_data).decode('utf-8')

    return license_key


def generate_license(tin, database_uuid, edition, max_pos_devices, maintenance_expiry):
    """Generate a signed license key"""

    license_data = {
        'tin': tin,
        'database_uuid': database_uuid,
        'edition': edition,
        'max_pos_devices': max_pos_devices,
        'maintenance_expiry': maintenance_expiry,
        'issued_date': datetime.now().isoformat(),
    }

    print("=== License Data ===")
    print(json.dumps(license_data, indent=2))
    print()

    print("⚠ WARNING: This tool requires your PRIVATE KEY")
    print("The private key should be stored securely and never shared.")
    print()

    private_key_path = input("Enter path to private key PEM file: ")

    try:
        with open(private_key_path, 'rb') as f:
            private_key_pem = f.read()
    except Exception as e:
        print(f"Error reading private key: {e}")
        return None

    license_key = sign_license(private_key_pem, license_data)

    return license_key


def main():
    parser = argparse.ArgumentParser(
        description='Generate signed license keys for RRA EBM module'
    )

    parser.add_argument('--tin', required=True, help='Company TIN')
    parser.add_argument('--db-uuid', required=True, help='Database UUID')
    parser.add_argument('--edition', required=True, choices=['starter', 'standard', 'enterprise'],
                        help='License edition')
    parser.add_argument('--max-pos', type=int, required=True, help='Maximum POS devices')
    parser.add_argument('--expiry', required=True, help='Maintenance expiry date (YYYY-MM-DD)')

    parser.add_argument('--generate-keys', action='store_true',
                        help='Generate new RSA key pair')

    args = parser.parse_args()

    if args.generate_keys:
        print("Generating RSA key pair...")
        private_pem, public_pem = generate_key_pair()

        with open('private_key.pem', 'wb') as f:
            f.write(private_pem)
        print("✓ Private key saved to: private_key.pem")

        with open('public_key.pem', 'wb') as f:
            f.write(public_pem)
        print("✓ Public key saved to: public_key.pem")

        print()
        print("⚠ IMPORTANT:")
        print("- Store private_key.pem securely and NEVER share it")
        print("- Update the PUBLIC_KEY_PEM in models/license.py with the public key")
        print()
        return

    try:
        datetime.fromisoformat(args.expiry)
    except ValueError:
        print("Error: Invalid date format. Use YYYY-MM-DD")
        return

    license_key = generate_license(
        args.tin,
        args.db_uuid,
        args.edition,
        args.max_pos,
        args.expiry
    )

    if license_key:
        print()
        print("=== Generated License Key ===")
        print(license_key)
        print()

        output_file = f"license_{args.tin}_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(output_file, 'w') as f:
            f.write(license_key)

        print(f"✓ License key saved to: {output_file}")
        print()
        print("Instructions:")
        print("1. Send this license key to the customer")
        print("2. Customer pastes it in Odoo: RRA EBM > Configuration > Licenses")
        print("3. Customer validates and activates the license")


if __name__ == '__main__':
    main()
