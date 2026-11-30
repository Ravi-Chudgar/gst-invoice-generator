#!/usr/bin/env python3
"""
CLI interface for Invoice Generator
Usage: python invoice_cli.py [command] [options]
Supports Indian GST billing format (INR)
"""

import argparse
import json
from datetime import datetime
from invoice_generator import (
    InvoiceManager, InvoiceFormatter, Customer,
    company_info_default, INDIAN_GST_RATES
)
import sys


def cmd_create(args):
    """Create a new invoice"""
    manager = InvoiceManager(args.company_info if args.company_info else None)

    invoice = manager.create_invoice(args.invoice_number)

    # Load customer from file if provided
    if args.customer:
        with open(args.customer, 'r') as f:
            customer_data = json.load(f)
        invoice.customer = Customer(**customer_data)
    else:
        print("Customer information required. Use --customer flag or add interactively.")
        return

    # Load services from file if provided
    if args.services:
        with open(args.services, 'r') as f:
            services = json.load(f)
        for service in services:
            # Support tax_type parameter for GST
            tax_type = service.get('tax_type', 'cgst_sgst')
            invoice.add_service(
                service['description'],
                service['quantity'],
                service['unit_price'],
                service.get('tax_rate', 0.0),
                tax_type
            )
    else:
        print("Services information required. Use --services flag.")
        return

    # Set dates
    if args.issue_date:
        invoice.issue_date = args.issue_date
    if args.due_date:
        invoice.due_date = args.due_date

    # Generate output
    if args.output_format == 'html':
        if args.output:
            manager.save_html(invoice.invoice_number, args.output)
            print(f"✓ HTML invoice saved to: {args.output}")
        else:
            print(InvoiceFormatter.generate_invoice_html(invoice))
    else:
        print(InvoiceFormatter.generate_invoice_text(invoice))


def cmd_customer_template():
    """Generate a customer JSON template for Indian GST billing"""
    template = {
        "name": "John Doe",
        "email": "john@example.com",
        "address": "123 Main Street, Mumbai, Maharashtra 400001",
        "company": "Example Corp",
        "contact_person": "John Doe",
        "state": "Maharashtra",
        "gstin": "27AABCCDDEEFFG"
    }
    print(json.dumps(template, indent=2))


def cmd_services_template():
    """Generate a services JSON template with Indian GST options"""
    template = [
        {
            "description": "Website Design - Homepage",
            "quantity": 1,
            "unit_price": 5000.00,
            "tax_rate": 0.18,
            "tax_type": "cgst_sgst"
        },
        {
            "description": "Homepage + 5 Inner Pages",
            "quantity": 5,
            "unit_price": 1000.00,
            "tax_rate": 0.18,
            "tax_type": "cgst_sgst"
        },
        {
            "description": "Development Hours",
            "quantity": 20,
            "unit_price": 750.00,
            "tax_rate": 0.05,
            "tax_type": "cgst_sgst"
        }
    ]
    print(json.dumps(template, indent=2))


def cmd_gst_info():
    """Display Indian GST rates"""
    print("\n📋 Indian GST Rates (2024-25)\n")
    print("| Rate | Type | CGST | SGST | IGST |")
    print("|------|------|------|------|------|")
    print(f"| 18%  | cgst_sgst_18 | 9% | 9% | - |")
    print(f"| 12%  | cgst_sgst_12 | 6% | 6% | - |")
    print(f"| 9%   | cgst_sgst_9 | 4.5% | 4.5% | - |")
    print(f"| 5%   | cgst_sgst_5 | 2.5% | 2.5% | - |")
    print(f"| 18%  | igst_18 | - | - | 18% |\n")


def cmd_gst_template():
    """Generate a GST invoice template JSON"""
    template = {
        "company_info": {
            "name": "Your Company Pvt Ltd",
            "address": "123 Business Street, Mumbai, Maharashtra 400001",
            "email": "billing@yourcompany.com",
            "phone": "+91 98765 43210",
            "website": "www.yourcompany.com",
            "gstin": "27AABCCDDEEFFG",
            "pan": "AAAAA1234A"
        },
        "customer": {
            "name": "Client Name",
            "email": "client@example.com",
            "address": "Client Address, City, State PIN",
            "company": "Client Company Ltd",
            "contact_person": "Contact Name",
            "state": "Maharashtra",
            "gstin": "27XXYYZZABCDEFF"
        },
        "services": [
            {
                "description": "Service Description",
                "quantity": 1,
                "unit_price": 1000.00,
                "tax_rate": 0.18,
                "tax_type": "cgst_sgst"
            }
        ]
    }
    print(json.dumps(template, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description='Website Services Invoice Generator (Indian GST Format - INR)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Generate customer template (Indian GST format)
  %(prog)s template-customer > customer.json

  # Generate services template (with GST rates)
  %(prog)s template-services > services.json

  # Generate full GST invoice template
  %(prog)s gst-template > gst_template.json

  # Show GST rates
  %(prog)s gst-info

  # Generate HTML invoice (INR)
  %(prog)s create \
    --customer customer.json \
    --services services.json \
    --output-format html \
    --output invoice.html

  # Generate text invoice (INR)
  %(prog)s create \
    --customer customer.json \
    --services services.json
'''
    )

    subparsers = parser.add_subparsers(dest='command', help='Command')

    # Create command
    create_parser = subparsers.add_parser('create', help='Create an invoice')
    create_parser.add_argument('--invoice-number', help='Invoice number (auto-generated if not provided)')
    create_parser.add_argument('--customer', help='Path to customer JSON file')
    create_parser.add_argument('--services', help='Path to services JSON file')
    create_parser.add_argument('--issue-date', help='Issue date (YYYY-MM-DD)')
    create_parser.add_argument('--due-date', help='Due date (YYYY-MM-DD)')
    create_parser.add_argument('--company-info', help='Path to company info JSON file')
    create_parser.add_argument('--output-format', choices=['html', 'text'], default='text',
                               help='Output format (default: text)')
    create_parser.add_argument('--output', help='Output file path')

    # Template commands
    subparsers.add_parser('template-customer', help='Generate customer JSON template (Indian GST)')
    subparsers.add_parser('template-services', help='Generate services JSON template (with GST rates)')
    subparsers.add_parser('gst-template', help='Generate complete GST invoice template')
    subparsers.add_parser('gst-info', help='Display Indian GST rates')

    args = parser.parse_args()

    if args.command == 'template-customer':
        cmd_customer_template()
    elif args.command == 'template-services':
        cmd_services_template()
    elif args.command == 'gst-template':
        cmd_gst_template()
    elif args.command == 'gst-info':
        cmd_gst_info()
    elif args.command == 'create':
        cmd_create(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()