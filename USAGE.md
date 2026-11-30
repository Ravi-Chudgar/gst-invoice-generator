# Invoice Generator - Quick Start Guide

## How to Edit Customer Name and Service Details

### Option 1: Interactive Builder (Recommended)
```bash
python3 invoice_builder.py
```
This provides a menu-driven interface where you can:
- **Edit Customer Information**: Enter customer name, company, address, email, state, GSTIN
- **Add/Edit Services**: Add as many services as needed with description, quantity, price, and GST rate
- **Automatic Calculation**: Totals are calculated automatically
- **One-click PDF Export**: Generate HTML, then save as PDF in browser

### Option 2: CLI with JSON Files
1. Create/edit customer JSON:
```bash
python3 invoice_cli.py template-customer > customer.json
# Edit customer.json with your text editor
```

2. Create/edit services JSON:
```bash
python3 invoice_cli.py template-services > services.json
# Edit services.json with your text editor
```

3. Generate invoice:
```bash
python3 invoice_cli.py create --customer customer.json --services services.json --output-format html --output invoice.html
```

### Option 3: Python Script
```python
from invoice_builder import InvoiceBuilder

builder = InvoiceBuilder()

# Edit Customer Details (Indian GST Format)
builder.set_customer(
    name='Acme Corporation',           # ← EDIT: Customer name
    email='billing@acme.com',          # ← EDIT: Customer email
    address='123 Business St, NYC',  # ← EDIT: Customer address
    company='Example Corp',            # ← EDIT: Company name (optional)
    contact='John Doe',                # ← EDIT: Contact person (optional)
    state='Maharashtra',             # ← EDIT: State for GST (optional)
    gstin='27AABCCDDEEFFG'           # ← EDIT: Customer GSTIN (optional)
)

# Edit Services (add as many as needed)
builder.add_service('Website Design', 1, 5000)        # qty, price, tax%
builder.add_service('Development', 20, 1500)          # description, qty, price, tax_rate
builder.add_service('Hosting Setup', 1, 500)          # Add more services as needed

# Generate HTML
builder.save_html('my_invoice.html')

# Generate Text
builder.save_text('my_invoice.txt')
```

## How to Export as PDF (One Click)

### Method 1: Interactive Builder (Easiest)
```bash
python3 invoice_builder.py
```
→ Navigate to "Generate Invoice" → "Open HTML in Browser"
→ In browser: **File > Print > Save as PDF**

### Method 2: Direct HTML + Print to PDF
```bash
python3 -c "
from invoice_builder import InvoiceBuilder
builder = InvoiceBuilder()
builder.set_customer('Name', 'email@test.com', 'Address')
builder.add_service('Service', 1, 5000)
builder.save_html('invoice.html')
"
```
Then open `invoice.html` in browser and print to PDF.

### Method 3: Using WeasyPrint (Direct PDF Generation)
```bash
pip install weasyprint --break-system-packages
```
Then in Python:
```python
from weasyprint import HTML
builder.save_html('invoice.html')
HTML('invoice.html').write_pdf('invoice.pdf')
```

## Indian GST Billing Format (INR)

### GST Rates Available
The system supports the following Indian GST rates:

| Rate | Type | CGST | SGST | IGST |
|------|------|------|------|------|
| 18% | cgst_sgst_18 | 9% | 9% | - |
| 12% | cgst_sgst_12 | 6% | 6% | - |
| 9% | cgst_sgst_9 | 4.5% | 4.5% | - |
| 5% | cgst_sgst_5 | 2.5% | 2.5% | - |
| 18% | igst_18 | - | - | 18% |

### Sample Service Types for Website Services (INR)

```json
[
  {"description": "Website Design - Homepage", "quantity": 1, "unit_price": 5000.00},
  {"description": "Homepage + 5 Inner Pages", "quantity": 5, "unit_price": 1000.00},
  {"description": "Responsive Design Setup", "quantity": 1, "unit_price": 3000.00},
  {"description": "SEO Optimization Package", "quantity": 1, "unit_price": 2500.00},
  {"description": "Development Hours", "quantity": 20, "unit_price": 750.00},
  {"description": "Hosting Setup & Configuration", "quantity": 1, "unit_price": 1500.00},
  {"description": "CMS Integration (WordPress)", "quantity": 1, "unit_price": 4000.00},
  {"description": "E-commerce Setup", "quantity": 1, "unit_price": 6000.00}
]
```

## Files Created

| File | Purpose |
|------|---------|
| `invoice_generator.py` | Core Python module |
| `invoice_builder.py` | Interactive CLI builder |
| `invoice_cli.py` | JSON-based CLI |
| `customer.json` | Customer template |
| `services.json` | Services template |
| `company_info.json` | Your business info |

## Run Commands

```bash
# Interactive mode (menu-driven)
python3 invoice_builder.py

# CLI mode with JSON files
python3 invoice_cli.py create --customer customer.json --services services.json --output invoice.html

# Quick test
python3 -c "from invoice_builder import InvoiceBuilder; b=InvoiceBuilder(); b.set_customer('Test', 'test@test.com', '123 St'); b.add_service('Service', 1, 5000); b.save_html('test.html')"
```

## Invoice Output Format

The generated HTML and text invoices include:

1. **Company Information** with GSTIN badge
2. **Customer Details** including GSTIN (if provided)
3. **Place of Supply** for GST compliance
4. **Service Table** with description, quantity, rate, and amount
5. **GST Tax Breakdown**:
   - Subtotal
   - CGST + SGST (for intra-state) or IGST (for inter-state)
   - Total Amount
6. **Tax Invoice Footer** with PAN and GSTIN