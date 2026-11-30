# Website Services Invoice Generator

A professional invoice generator for website services businesses with automatic calculations and clean, modern formatting. **Now with Indian GST billing support (INR currency).**

## Features

- **Automatic Total Calculation**: Subtotal, tax, and total due are calculated automatically
- **Indian GST Tax Support**: CGST/SGST for intra-state, IGST for inter-state transactions
- **INR Currency**: All amounts displayed with ₹ symbol
- **Two Output Formats**: HTML (printable, browser-ready) and plain text
- **Comprehensive Service Tracking**: Track quantity, unit price, and tax for each service
- **Customer Management**: Store customer details with company name, address, and GSTIN
- **Interactive Mode**: Easy-to-use command-line interface
- **Batch Processing**: Generate multiple invoices from JSON files
- **Tax Invoice Format**: Professional tax invoice with GSTIN badge display

## Installation

No external dependencies required - uses Python standard library only.

```bash
python3 invoice_generator.py  # Interactive mode
python3 invoice_cli.py --help  # CLI usage
```

## Quick Start (Interactive Mode)

```bash
python3 invoice_generator.py
```

This will guide you through:
1. Customer information (name, email, address, GSTIN)
2. Service items (add as many as needed with GST rates)
3. Invoice details (dates, terms, notes)
4. Output format selection

## CLI Usage

### Create an invoice from JSON files:

```bash
# Generate HTML invoice
python3 invoice_cli.py create \
  --customer customer.json \
  --services services.json \
  --output-format html \
  --output invoice.html

# Generate text invoice
python3 invoice_cli.py create \
  --customer customer.json \
  --services services.json \
  --output-format text
```

### Generate templates:

```bash
# Customer template (Indian GST format)
python3 invoice_cli.py template-customer > customer.json

# Services template (with GST rates)
python3 invoice_cli.py template-services > services.json

# Full GST invoice template
python3 invoice_cli.py gst-template > gst_template.json
```

### Show GST rates:

```bash
python3 invoice_cli.py gst-info
```

## Indian GST Billing Format (INR)

### GST Rates Available

| Rate | Type | CGST | SGST | IGST |
|------|------|------|------|------|
| 18% | cgst_sgst_18 | 9% | 9% | - |
| 12% | cgst_sgst_12 | 6% | 6% | - |
| 9% | cgst_sgst_9 | 4.5% | 4.5% | - |
| 5% | cgst_sgst_5 | 2.5% | 2.5% | - |
| 18% | igst_18 | - | - | 18% |

### Sample customer.json (Indian GST format)
```json
{
  "name": "John Smith",
  "email": "john@example.com",
  "address": "456 Business Ave, Mumbai, Maharashtra 400001",
  "company": "Example Business Inc.",
  "contact_person": "John Smith",
  "state": "Maharashtra",
  "gstin": "27AABCCDDEEFFG"
}
```

### Sample services.json (with GST rates)
```json
[
  {
    "description": "Website Design - Homepage",
    "quantity": 1,
    "unit_price": 5000.00,
    "tax_rate": 0.18,
    "tax_type": "cgst_sgst"
  },
  {
    "description": "Responsive Design Setup",
    "quantity": 1,
    "unit_price": 3000.00,
    "tax_rate": 0.05,
    "tax_type": "cgst_sgst"
  }
]
```

## JSON File Structure

### customer.json (Indian GST Format)
```json
{
  "name": "John Smith",
  "email": "john@example.com",
  "address": "456 Business Ave, Mumbai, Maharashtra 400001",
  "company": "Example Business Inc.",
  "contact_person": "John Smith",
  "state": "Maharashtra",
  "gstin": "27AABCCDDEEFFG"
}
```

### services.json
```json
[
  {
    "description": "Website Design - Homepage",
    "quantity": 1,
    "unit_price": 5000.00,
    "tax_rate": 0.18,
    "tax_type": "cgst_sgst"
  },
  {
    "description": "Development - 20 hours",
    "quantity": 20,
    "unit_price": 750.00,
    "tax_rate": 0.05,
    "tax_type": "cgst_sgst"
  }
]
```

## Programmatic Usage

```python
from invoice_generator import InvoiceManager, InvoiceFormatter, Customer

# Create invoice manager
manager = InvoiceManager()

# Create invoice
invoice = manager.create_invoice("INV-001")

# Set customer with GST details
invoice.customer = Customer(
    name="John Smith",
    email="john@example.com",
    address="123 Main St, Mumbai, Maharashtra 400001",
    company="Example Corp",
    contact_person="John Smith",
    state="Maharashtra",
    gstin="27AABCCDDEEFFG"
)

# Add services with GST
invoice.add_service("Website Design - Homepage", 1, 5000.00, 0.18, "cgst_sgst")
invoice.add_service("Development - 20 hours", 20, 750.00, 0.05, "cgst_sgst")

# Get totals
totals = invoice.calculate_totals()
print(f"Total Due: {totals['total_due']}")  # ₹27500.00

# Generate HTML
html = InvoiceFormatter.generate_invoice_html(invoice)
with open('invoice.html', 'w') as f:
    f.write(html)
```

## Output Examples (Indian GST Format)

### Text Invoice Output
```
======================================================================
                             TAX INVOICE
======================================================================

Invoice #: INV-202611-0001
Invoice Date: 2026-11-30
Due Date: 2026-11-30
Place of Supply: Maharashtra

----------------------------------------------------------------------
                         Billed To:
----------------------------------------------------------------------
  John Smith
  Company: Example Business Inc.
  456 Business Ave, Mumbai, Maharashtra 400001
  Email: john@example.com
  GSTIN: 27AABCCDDEEFFG

----------------------------------------------------------------------
Website Services Co.
123 Web Dev Lane, Tech City, TC 12345
Email: billing@websiteservices.com
Phone: +91 12345 67890
GSTIN: 27AABCCDDEEFFG
======================================================================

Description of Services                          Qty       Rate       Amount
----------------------------------------------------------------------
Website Design - Homepage                          1   ₹5000.00     ₹5000.00
Responsive Design Setup                            1   ₹3000.00     ₹3000.00
----------------------------------------------------------------------
Subtotal:                                                  ₹8000.00
CGST @ 9%:                                                    ₹360.00
SGST @ 9%:                                                    ₹360.00
Total Tax:                                                  ₹720.00
Total Amount:                                              ₹8720.00
======================================================================

Thank you for your business!
======================================================================
```

### HTML Invoice Features
- Modern, responsive design with Indian styling
- GSTIN badges for company and customer
- Tax breakdown showing CGST/SGST or IGST separately
- Place of Supply field for GST compliance
- Print-ready with proper formatting
- Professional color scheme
- Mobile-friendly layout
- Can be opened in any browser and printed

## Service Types Common for Web Services (INR)

The generator handles:
- Website design (pages, sections)
- Development hours (hourly billing)
- Hosting setup and configuration
- SEO optimization packages
- Content management systems
- E-commerce setup
- Maintenance contracts
- Domain registration
- SSL certificates

## Customization

To customize company information, modify the `company_info` dictionary:

```python
custom_company_info = {
    'name': 'Your Company Name',
    'address': '123 Your Street, Mumbai, Maharashtra 400001',
    'email': 'billing@yourcompany.com',
    'phone': '+91 98765 43210',
    'website': 'www.yourcompany.com',
    'gstin': '27AABCCDDEEFFG',
    'pan': 'AAAAA1234A'
}

manager = InvoiceManager(custom_company_info)
```

## PDF Export

### Method 1: Browser Print-to-PDF
1. Open the generated HTML file in a browser
2. Press `Ctrl+P` (or Cmd+P on Mac)
3. Select "Save as PDF" as the destination
4. Click "Save"

### Method 2: WeasyPrint (Direct PDF Generation)
```bash
pip install weasyprint --break-system-packages
```
Then in Python:
```python
from weasyprint import HTML
builder.save_html('invoice.html')
HTML('invoice.html').write_pdf('invoice.pdf')
```

## License

Free to use for your business invoicing needs.