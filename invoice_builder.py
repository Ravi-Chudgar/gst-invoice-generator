#!/usr/bin/env python3
"""
Invoice Builder - Interactive CLI with PDF Generation
Features:
- Edit customer name and service details
- Automatic total calculation
- One-click PDF export (via print-to-PDF)
- Web server mode for browser interface
- Indian GST billing (INR)
"""

import os
import webbrowser
from datetime import datetime
from decimal import Decimal

try:
    from flask import Flask, request, render_template_string
    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False

from invoice_generator import (
    InvoiceManager, InvoiceFormatter, Customer,
    company_info_default, INDIAN_GST_RATES
)


class InvoiceBuilder:
    """Interactive invoice builder with editing capabilities"""

    def __init__(self, company_info=None):
        self.manager = InvoiceManager(company_info or company_info_default)
        self.invoice = None
        self.customer = None
        self.services = []

    def create_new_invoice(self, invoice_number=None):
        """Create a new invoice"""
        self.invoice = self.manager.create_invoice(invoice_number)
        self.services = []
        return self.invoice

    def set_customer(self, name, email, address, company='', contact='', state='Maharashtra', gstin=None):
        """Set customer information with GST details"""
        self.customer = Customer(
            name=name,
            email=email,
            address=address,
            company=company or None,
            contact_person=contact or None,
            state=state,
            gstin=gstin
        )
        if self.invoice:
            self.invoice.customer = self.customer

    def add_service(self, description, quantity, unit_price):
        """Add or update a service with GST tax type"""
        service = {
            'description': description,
            'quantity': quantity,
            'unit_price': Decimal(str(unit_price)),
            
        }
        self.services.append(service)

    def edit_service(self, index, description, quantity, unit_price, tax_rate=0.0, tax_type='cgst_sgst'):
        """Edit an existing service"""
        if 0 <= index < len(self.services):
            self.services[index] = {
                'description': description,
                'quantity': quantity,
                'unit_price': Decimal(str(unit_price))
                
            }

    def remove_service(self, index):
        """Remove a service"""
        if 0 <= index < len(self.services):
            return self.services.pop(index)

    def calculate_totals(self):
        """Calculate invoice totals - simple 18% GST calculation"""
        subtotal = sum(s['quantity'] * s['unit_price'] for s in self.services)
        # Apply 18% GST (can be customized per service)
        avg_tax_rate = 0.18  # Default 18%
        if self.services:
            # Calculate weighted average tax rate from services
            total_val = sum(s['quantity'] * s['unit_price'] for s in self.services)
            if total_val > 0:
                avg_tax_rate = sum(s.get('tax_rate', 0.18) for s in self.services) / len(self.services)
        tax = subtotal * Decimal(str(avg_tax_rate))
        total = subtotal + tax

        return {
            'subtotal': subtotal.quantize(Decimal('0.01')),
            'tax': tax.quantize(Decimal('0.01')),
            'total': total.quantize(Decimal('0.01'))
        }

    def ensure_invoice(self, invoice_number=None):
        """Ensure an invoice exists, creating one if needed"""
        if self.invoice is None:
            self.invoice = self.manager.create_invoice(invoice_number)
        return self.invoice

    def apply_to_invoice(self):
        """Apply all services to the invoice with GST support"""
        if self.invoice and self.customer:
            self.invoice.customer = self.customer
            self.invoice.service_items = []
            for s in self.services:
                self.invoice.add_service(
                    s['description'],
                    int(s['quantity']),
                    float(s['unit_price']),
                    float(s['tax_rate']),
                    s.get('tax_type', 'cgst_sgst')
                )

    def save_html(self, filepath):
        """Save HTML invoice"""
        self.ensure_invoice()
        self.apply_to_invoice()
        html = InvoiceFormatter.generate_invoice_html(self.invoice)
        with open(filepath, 'w') as f:
            f.write(html)
        return html

    def save_text(self, filepath):
        """Save text invoice"""
        self.ensure_invoice()
        self.apply_to_invoice()
        text = InvoiceFormatter.generate_invoice_text(self.invoice)
        with open(filepath, 'w') as f:
            f.write(text)
        return text

    def get_summary(self, currency='INR'):
        """Get invoice summary with INR support"""
        totals = self.calculate_totals()
        inv_num = self.invoice.invoice_number if self.invoice else 'N/A'
        cust_name = self.customer.name if self.customer else 'N/A'
        symbol = '₹' if currency == 'INR' else '$'
        return {
            'invoice_number': inv_num,
            'customer': cust_name,
            'num_services': len(self.services),
            'subtotal': f"{symbol}{totals['subtotal']:.2f}",
            'tax': f"{symbol}{totals['tax']:.2f}",
            'total_due': f"{symbol}{totals['total']:.2f}"
        }


def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    """Print a formatted header"""
    clear_screen()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


def edit_customer(builder):
    """Edit customer information with GST details"""
    print_header("Customer Information (Indian GST Format)")

    name = input(f"Customer Name [{builder.customer.name if builder.customer else ''}]: ").strip()
    if not name:
        print("✗ Customer name is required!")
        input("Press Enter to continue...")
        return False

    email = input(f"Email [{builder.customer.email if builder.customer else ''}]: ").strip()
    address = input(f"Address [{builder.customer.address if builder.customer else ''}]: ").strip()
    company = input("Company (optional): ").strip()
    contact = input("Contact Person (optional): ").strip()
    state = input(f"State [{builder.customer.state if builder.customer else 'Maharashtra'}]: ").strip() or "Maharashtra"
    gstin = input("Customer GSTIN (optional): ").strip() or None

    builder.set_customer(name, email, address, company or None, contact or None, state, gstin)
    print(f"\n✓ Customer saved: {name}")
    input("Press Enter to continue...")
    return True


def manage_services(builder):
    """Add/edit/remove services with GST support"""
    GST_RATES = {
        '1': ('cgst_sgst_18', 0.18, '18% (CGST 9% + SGST 9%)'),
        '2': ('cgst_sgst_12', 0.12, '12% (CGST 6% + SGST 6%)'),
        '3': ('cgst_sgst_9', 0.09, '9% (CGST 4.5% + SGST 4.5%)'),
        '4': ('cgst_sgst_5', 0.05, '5% (CGST 2.5% + SGST 2.5%)'),
        '5': ('igst_18', 0.18, '18% IGST'),
        '0': ('none', 0.0, 'No Tax')
    }

    while True:
        clear_screen()
        print_header("Service Items (INR)")

        totals = builder.calculate_totals()
        cgst = sum(s['quantity'] * s['unit_price'] * Decimal(str(GST_RATES.get(s.get('tax_rate', 0.18), (None, 0.18))[1])) for s in builder.services)

        print(f"\n📊 Current Totals:")
        print(f"   Subtotal (₹): {totals['subtotal']:.2f}")
        print(f"   Total Tax (₹): {totals['tax']:.2f}")
        print(f"   Total Due (₹): {totals['total']:.2f}")

        print(f"\n📋 Services ({len(builder.services)}):")
        for i, s in enumerate(builder.services, 1):
            tax_info = GST_RATES.get(str(s['tax_rate']), (None, 0.18, ''))
            print(f"   {i}. {s['description'][:40]}")
            print(f"      Qty: {s['quantity']}, Rate: ₹{s['unit_price']:.2f}, Tax: {tax_info[2] if isinstance(tax_info[2], str) else str(s['tax_rate']*100)+'%'}")

        print("\nOptions:")
        print("   1. Add New Service")
        print("   2. Edit Service")
        print("   3. Remove Service")
        print("   4. Back to Main Menu")

        choice = input("\n   Select (1-4): ").strip()

        if choice == '1':
            add_service_interactive(builder, GST_RATES)
        elif choice == '2':
            edit_service_interactive(builder, GST_RATES)
        elif choice == '3':
            remove_service_interactive(builder)
        elif choice == '4':
            break


def add_service_interactive(builder, GST_RATES=None):
    """Add a new service interactively with GST options"""
    print_header("Add New Service (INR)")

    desc = input("Service Description: ").strip()
    if not desc:
        input("✗ Description is required! Press Enter to continue...")
        return

    try:
        qty = int(input("Quantity [1]: ").strip() or "1")
        price = float(input("Unit Price (₹): ").strip() or "0")

        print("\nGST Rates:")
        print("  1. cgst_sgst_18 - 18% (CGST 9% + SGST 9%)")
        print("  2. cgst_sgst_12 - 12% (CGST 6% + SGST 6%)")
        print("  3. cgst_sgst_9 - 9% (CGST 4.5% + SGST 4.5%)")
        print("  4. cgst_sgst_5 - 5% (CGST 2.5% + SGST 2.5%)")
        print("  5. igst_18 - 18% IGST (inter-state)")
        print("  0. None - No tax")

        tax_choice = input("Select tax rate (1-5 or 0) [1]: ").strip() or "1"
        tax_type_name, tax_rate, tax_desc = GST_RATES.get(tax_choice, ('cgst_sgst_18', 0.18, '18% (CGST 9% + SGST 9%)'))

        builder.add_service(desc, qty, price, tax_rate, tax_type_name)
        print(f"\n✓ Service added: {desc}")
        print(f"  Tax: {tax_desc}")
    except ValueError:
        input("✗ Invalid input! Press Enter to continue...")

    input("Press Enter to continue...")


def edit_service_interactive(builder, GST_RATES=None):
    """Edit an existing service"""
    if not builder.services:
        input("No services to edit! Press Enter to continue...")
        return

    print_header("Edit Service (INR)")

    try:
        idx = int(input(f"Service number (1-{len(builder.services)}): "))
        idx -= 1

        if 0 <= idx < len(builder.services):
            s = builder.services[idx]
            print(f"\nEditing: {s['description']}")

            desc = input(f"New Description [Enter to keep]: ").strip() or s['description']
            qty = int(input(f"Quantity [{s['quantity']}]: ").strip() or str(s['quantity']))
            price = float(input(f"Unit Price (₹) [{s['unit_price']}]: ").strip() or str(s['unit_price']))

            print("\nGST Rates:")
            print("  1. cgst_sgst_18 - 18% (CGST 9% + SGST 9%)")
            print("  2. cgst_sgst_12 - 12% (CGST 6% + SGST 6%)")
            print("  3. cgst_sgst_9 - 9% (CGST 4.5% + SGST 4.5%)")
            print("  4. cgst_sgst_5 - 5% (CGST 2.5% + SGST 2.5%)")
            print("  0. None - No tax")

            tax_choice = input(f"Tax rate [{GST_RATES.get(str(s['tax_rate']), (None, 0.18, ''))[2] or '18%'}]: ").strip()
            tax_type_name, tax_rate, tax_desc = GST_RATES.get(tax_choice, ('cgst_sgst_18', 0.18, '18% (CGST 9% + SGST 9%)'))

            builder.edit_service(idx, desc, qty, price, tax_rate, tax_type_name)
            print(f"\n✓ Service updated!")
    except (ValueError, IndexError):
        input("✗ Invalid input! Press Enter to continue...")

    input("Press Enter to continue...")


def remove_service_interactive(builder):
    """Remove a service"""
    if not builder.services:
        input("No services to remove! Press Enter to continue...")
        return

    print_header("Remove Service")

    try:
        idx = int(input(f"Service number (1-{len(builder.services)}): "))

        if 1 <= idx <= len(builder.services):
            removed = builder.remove_service(idx - 1)
            print(f"\n✓ Removed: {removed['description']}")
        else:
            input("✗ Invalid service number! Press Enter to continue...")
    except ValueError:
        input("✗ Invalid input! Press Enter to continue...")

    input("Press Enter to continue...")


def generate_invoice(builder):
    """Generate the final invoice in INR/Indian GST format"""
    print_header("Generate Invoice (INR)")

    # Verify customer
    if not builder.customer or not builder.customer.name:
        print("✗ No customer information!")
        edit_customer(builder)
        if not builder.customer or not builder.customer.name:
            input("Press Enter to return to menu...")
            return

    # Verify services
    if not builder.services:
        print("✗ No services added!")
        input("Press Enter to add services..."); return

    # Get invoice details
    invoice_number = input("Invoice Number (ENTER for auto-generate): ").strip() or None
    issue_date = input(f"Issue Date [YYYY-MM-DD, default today]: ").strip() or datetime.now().strftime('%Y-%m-%d')
    due_date = input("Due Date (optional, YYYY-MM-DD): ").strip() or None
    due_days = input("Due in how many days? [30]: ").strip() or "30"

    # Apply settings
    builder.invoice.issue_date = issue_date
    builder.invoice.due_date = due_date
    builder.invoice.payment_terms = f"Net {due_days} days"

    # Apply customer with GST info
    builder.customer.state = builder.customer.state or "Maharashtra"
    builder.apply_to_invoice()

    # Show summary
    totals = builder.calculate_totals()

    print("\n" + "=" * 60)
    print("  TAX INVOICE SUMMARY (INR)")
    print("=" * 60)
    print(f"  Invoice #: {builder.invoice.invoice_number}")
    print(f"  Customer: {builder.customer.name}")
    print(f"  Company: {builder.customer.company or 'N/A'}")
    print(f"  Services: {len(builder.services)} items")
    print("-" * 60)
    for s in builder.services:
        line = s['quantity'] * s['unit_price']
        print(f"    {s['description'][:40]:<40} ₹{line:>10.2f}")
    print("-" * 60)
    print(f"  Subtotal:                                         ₹{totals['subtotal']:>10.2f}")
    print(f"  Total Tax (GST):                                ₹{totals['tax']:>10.2f}")
    print(f"  TOTAL AMOUNT:                                   ₹{totals['total']:>10.2f}")
    print("=" * 60)

    print("\n📤 Generate Options:")
    print("   1. Save as HTML (with GST format)")
    print("   2. Save as Text (with GST format)")
    print("   3. Open HTML in Browser (for PDF export)")
    print("   4. Cancel")

    choice = input("\n   Select (1-3): ").strip()

    if choice == '1':
        filepath = input("HTML file path [invoice.html]: ").strip() or "invoice.html"
        builder.save_html(filepath)
        print(f"\n✓ HTML saved to: {filepath}")
        if not HAS_FLASK:
            print("  Tip: Open the HTML file in a browser and use File > Print > Save as PDF")
        input("Press Enter to continue...")

    elif choice == '2':
        filepath = input("Text file path [invoice.txt]: ").strip() or "invoice.txt"
        builder.save_text(filepath)
        print(f"\n✓ Text saved to: {filepath}")
        input("Press Enter to continue...")

    elif choice == '3':
        import webbrowser
        filepath = "invoice_preview.html"
        builder.save_html(filepath)
        print(f"\n✓ Opening browser...")
        print("  In the browser: File > Print > Save as PDF or use browser's print-to-PDF")
        file_url = f"file://{os.path.abspath(filepath)}"
        webbrowser.open(file_url)
        input("Press Enter when done...")


def show_totals(builder):
    """Display current totals in INR"""
    clear_screen()
    print_header("Invoice Summary (INR)")

    if not builder.customer:
        print("\nNo customer set yet.")
    else:
        print(f"\nCustomer: {builder.customer.name}")
        print(f"Company: {builder.customer.company or '(none)'}")

    print(f"\nServices ({len(builder.services)}):")
    for i, s in enumerate(builder.services, 1):
        tax_display = f"{s['tax_rate']*100:.0f}%" if s['tax_rate'] > 0 else "No Tax"
        print(f"  {i}. {s['description'][:50]}")
        print(f"     Qty: {s['quantity']}, Rate: ₹{s['unit_price']:.2f}, Tax: {tax_display}")

    totals = builder.calculate_totals()
    print("\n" + "-" * 40)
    print(f"Subtotal: ₹{totals['subtotal']:.2f}")
    print(f"Tax:      ₹{totals['tax']:.2f}")
    print(f"Total:    ₹{totals['total']:.2f}")
    print("-" * 40)

    input("\nPress Enter to continue...")


def main_menu(builder):
    """Main menu loop"""
    while True:
        clear_screen()
        summary = builder.get_summary()

        print_header("Website Services - Invoice Builder")
        print(f"\n📄 Invoice: {summary['invoice_number']}")

        print(f"👤 Customer: {summary['customer']}")
        print(f"📦 Services: {summary['num_services']} items")
        print(f"\n💰 Total Due: {summary['total_due']}")

        print("\n" + "-" * 60)
        print("Options:")
        print("   1. Edit Customer Information")
        print("   2. Manage Services")
        print("   3. View Totals Summary")
        print("   4. Generate Invoice")
        print("   5. Create New Invoice")
        print("   6. Exit")

        choice = input("\n   Select (1-6): ").strip()

        if choice == '1':
            edit_customer(builder)
        elif choice == '2':
            manage_services(builder)
        elif choice == '3':
            show_totals(builder)
        elif choice == '4':
            generate_invoice(builder)
        elif choice == '5':
            new_num = input("New Invoice Number (ENTER for auto): ").strip() or None
            builder.create_new_invoice(new_num)
            input("✓ New invoice created! Press Enter...");
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        else:
            input("Invalid choice. Press Enter...")


def start_web_server(port=8000):
    """Start the web interface server"""
    if not HAS_FLASK:
        print("❌ Flask is not installed!")
        print("📦 Install Flask: pip install flask")
        return

    # Store company info
    COMPANY_INFO = company_info_default.copy()

    # Import WeasyPrint if available
    try:
        from weasyprint import HTML as WeasyHTML
        HAS_WEASYPRINT = True
    except ImportError:
        HAS_WEASYPRINT = False

    # Create Flask app
    app = Flask(__name__)

    HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Invoice Generator</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, sans-serif; }
        body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; margin: 0; }
        .container { max-width: 900px; margin: 0 auto; background: white; border-radius: 12px; box-shadow: 0 10px 40px rgba(0,0,0,0.2); padding: 30px; }
        h1 { color: #2c3e50; text-align: center; margin-bottom: 10px; }
        .subtitle { text-align: center; color: #7f8c8d; margin-bottom: 30px; }
        .section { margin-bottom: 25px; padding: 20px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #3498db; }
        .section h2 { color: #2c3e50; margin-top: 0; margin-bottom: 15px; }
        .form-group { margin-bottom: 15px; }
        .form-group label { display: block; margin-bottom: 5px; font-weight: 500; color: #34495e; }
        .form-group input, .form-group select { width: 100%; padding: 10px 12px; border: 2px solid #dcdfe6; border-radius: 6px; font-size: 14px; }
        .form-group input:focus { outline: none; border-color: #3498db; }
        .form-row { display: flex; gap: 15px; flex-wrap: wrap; }
        .form-row .form-group { flex: 1; }
        .service-item { display: flex; gap: 10px; margin-bottom: 10px; background: white; padding: 15px; border-radius: 6px; border: 1px solid #eee; }
        .service-item input { flex: 1; padding: 8px; }
        .btn { padding: 12px 24px; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; font-weight: 500; transition: all 0.3s; }
        .btn-primary { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .btn-success { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); color: white; }
        .btn-danger { background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%); color: white; }
        .totals { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin-top: 15px; }
        .total-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.2); }
    </style>
</head>
<body>
    <div class="container">
        <h1>📝 Invoice Generator</h1>
        <p class="subtitle">Create professional invoices for your website services business</p>

        <div class="section">
            <h2>📋 Customer Information</h2>
            <div class="form-row">
                <div class="form-group">
                    <label>Customer Name *</label>
                    <input type="text" id="customerName" value="Acme Corporation" required>
                </div>
                <div class="form-group">
                    <label>Company</label>
                    <input type="text" id="customerCompany" value="Example Business Inc.">
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Email *</label>
                    <input type="email" id="customerEmail" value="billing@acme.com" required>
                </div>
                <div class="form-group">
                    <label>State (for GST) *</label>
                    <input type="text" id="customerState" value="Maharashtra">
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Phone</label>
                    <input type="text" id="customerPhone" value="+91 98765 43210">
                </div>
                <div class="form-group">
                    <label>Shop Details</label>
                    <input type="text" id="customerShop" placeholder="Shop #, Building, Area">
                </div>
            </div>
            <div class="form-group">
                <label>Address *</label>
                <input type="text" id="customerAddress" value="100 Business Ave, Mumbai, Maharashtra 400001" required>
            </div>
            <div class="form-group">
                <label>Customer GSTIN</label>
                <input type="text" id="customerGstin" placeholder="27AABCCDDEEFFG">
            </div>
        </div>

        <div class="section">
            <h2>📦 Services</h2>
            <div class="service-list" id="serviceList">
                <div class="service-item">
                    <input type="text" placeholder="Item name" value="Service 1" class="desc">
                    <input type="number" placeholder="Quantity" value="1" class="qty" style="width: 80px;">
                    <input type="number" placeholder="Price (₹)" value="0.00" class="price" style="width: 100px;">
                    <button class="remove-service" onclick="removeService(this)">❌</button>
                </div>
            </div>
            <button class="btn btn-primary" onclick="addService()">+ Add Service</button>
        </div>

        <div class="section">
            <h2>💰 Totals (18% GST)</h2>
            <div class="totals">
                <div class="total-row"><span>Subtotal:</span><span id="subtotal">₹0.00</span></div>
                <div class="total-row"><span>Tax (18%):</span><span id="tax">₹0.00</span></div>
                <div class="total-row"><span><strong>Total:</strong></span><span id="total"><strong>₹0.00</strong></span></div>
            </div>
        </div>

        <div class="section">
            <h2>📄 Generate Invoice</h2>
            <div style="display: flex; gap: 15px; flex-wrap: wrap;">
                <button class="btn btn-success" onclick="generateAndDownload()">📥 Download PDF</button>
                <button class="btn btn-primary" onclick="generateHTML()">🌐 View HTML</button>
            </div>
        </div>
    </div>

    <script>
        let serviceCount = 1;

        function calculateTotals() {
            let subtotal = 0;

            document.querySelectorAll('.service-item').forEach(item => {
                const desc = item.querySelector('.desc').value;
                if (!desc.trim()) return;

                const qty = parseFloat(item.querySelector('.qty').value) || 0;
                const price = parseFloat(item.querySelector('.price').value) || 0;

                const lineTotal = qty * price;
                subtotal += lineTotal;
            });

            // Simple 18% GST calculation
            const tax = subtotal * 0.18;
            const total = subtotal + tax;

            // Display simple tax breakdown
            document.getElementById('subtotal').textContent = '₹' + subtotal.toFixed(2);
            document.getElementById('tax').textContent = '₹' + tax.toFixed(2);
            document.getElementById('total').innerHTML = '<strong>₹' + total.toFixed(2) + '</strong>';

            return { subtotal: subtotal, tax: tax, total: total };
        }

        function addService() {
            serviceCount++;
            const list = document.getElementById('serviceList');
            const newItem = document.createElement('div');
            newItem.className = 'service-item';
            newItem.innerHTML = `
                <input type="text" placeholder="Item name" class="desc">
                <input type="number" placeholder="Quantity" value="1" class="qty" style="width: 80px;">
                <input type="number" placeholder="Price (₹)" value="0.00" class="price" style="width: 100px;">
                <button class="remove-service" onclick="removeService(this)">❌</button>
            `;
            list.appendChild(newItem);
            attachServiceListeners();
            calculateTotals();
        }

        function removeService(btn) {
            if (btn) btn.closest('.service-item').remove();
            else document.querySelector('.service-item:last-child')?.remove();
            calculateTotals();
        }

        function getInvoiceData() {
            const services = [];
            document.querySelectorAll('.service-item').forEach(item => {
                const desc = item.querySelector('.desc').value.trim();
                if (desc) {
                    services.push({
                        description: desc,
                        quantity: parseInt(item.querySelector('.qty').value) || 1,
                        unit_price: parseFloat(item.querySelector('.price').value) || 0,
                        tax_rate: 0.18, // 18% GST
                        tax_type: 'cgst_sgst' // Will be auto-determined by backend
                    });
                }
            });

            const totals = calculateTotals();

            return {
                customer: {
                    name: document.getElementById('customerName').value,
                    email: document.getElementById('customerEmail').value,
                    address: document.getElementById('customerAddress').value,
                    company: document.getElementById('customerCompany').value,
                    shop: document.getElementById('customerShop').value,
                    contact_person: document.getElementById('customerPhone').value,
                    state: document.getElementById('customerState').value,
                    gstin: document.getElementById('customerGstin').value
                },
                services: services,
                totals: totals
            };
        }

        async function generateAndDownload() {
            try {
                const data = getInvoiceData();
                const response = await fetch('/generate-pdf', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                if (!response.ok) {
                    alert('Error generating PDF: ' + response.statusText);
                    return;
                }
                const blob = await response.blob();
                if (blob.size === 0) {
                    alert('Error: Empty response received');
                    return;
                }
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                a.download = 'invoice.pdf';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }

        async function generateHTML() {
            try {
                const data = getInvoiceData();
                const response = await fetch('/generate-html', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                if (!response.ok) {
                    alert('Error generating HTML: ' + response.statusText);
                    return;
                }
                const html = await response.text();
                const preview = document.getElementById('preview');
                preview.innerHTML = `<iframe srcdoc="${html.replace(/"/g, '&quot;')}"></iframe>`;
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }

        function saveAsJSON() {
            const data = getInvoiceData();
            const blob = new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'});
            const url = window.location.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'invoice_data.json';
            a.click();
            window.location.revokeObjectURL(url);
        }

        function attachServiceListeners() {
            document.querySelectorAll('.service-item').forEach(item => {
                item.addEventListener('input', calculateTotalsDebounced);
            });
        }

        function calculateTotalsDebounced() {
            setTimeout(calculateTotals, 100);
        }

        // Initialize
        document.querySelectorAll('.service-item').forEach(item => {
            item.addEventListener('input', calculateTotalsDebounced);
        });
        calculateTotals();
    </script>
</body>
</html>
"""

    @app.route('/')
    def index():
        return render_template_string(HTML_TEMPLATE)

    @app.route('/generate-html', methods=['POST'])
    def generate_invoice_html():
        try:
            data = request.json

            # Create invoice
            invoice = InvoiceManager(COMPANY_INFO).create_invoice(data['customer']['name'] + '_inv')

            invoice.customer = Customer(
                name=data['customer']['name'],
                email=data['customer']['email'],
                address=data['customer']['address'],
                company=data['customer'].get('company', ''),
                contact_person=data['customer'].get('contact_person', ''),
                state=data['customer'].get('state', 'Maharashtra'),
                gstin=data['customer'].get('gstin', '')
            )

            for service in data.get('services', []):
                # Support tax_type parameter for Indian GST
                tax_type = service.get('tax_type', 'cgst_sgst')
                invoice.add_service(
                    service['description'],
                    service['quantity'],
                    service['unit_price'],
                    service.get('tax_rate', 0.0),
                    tax_type
                )

            # Generate HTML with INR currency
            return InvoiceFormatter.generate_invoice_html(invoice, currency='INR')
        except Exception as e:
            return f"Error: {str(e)}", 400

    @app.route('/generate-pdf', methods=['POST'])
    def generate_invoice_pdf():
        try:
            data = request.json

            # Create invoice
            invoice = InvoiceManager(COMPANY_INFO).create_invoice(data['customer']['name'] + '_inv')

            invoice.customer = Customer(
                name=data['customer']['name'],
                email=data['customer']['email'],
                address=data['customer']['address'],
                company=data['customer'].get('company', ''),
                contact_person=data['customer'].get('contact_person', ''),
                state=data['customer'].get('state', 'Maharashtra'),
                gstin=data['customer'].get('gstin', '')
            )

            for service in data.get('services', []):
                # Support tax_type parameter for Indian GST
                tax_type = service.get('tax_type', 'cgst_sgst')
                invoice.add_service(
                    service['description'],
                    service['quantity'],
                    service['unit_price'],
                    service.get('tax_rate', 0.0),
                    tax_type
                )

            # Generate HTML with INR currency
            html = InvoiceFormatter.generate_invoice_html(invoice, currency='INR')

            if HAS_WEASYPRINT:
                # Convert to PDF using WeasyPrint
                pdf = WeasyHTML(string=html).write_pdf()
                from io import BytesIO
                from flask import Response
                import uuid
                # Use UUID-based filename to avoid issues with spaces
                filename = f'invoice_{uuid.uuid4().hex[:8]}.pdf'
                buffer = BytesIO(pdf)
                buffer.seek(0)
                return Response(
                    buffer,
                    mimetype='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename="{filename}"'}
                )
                # Convert to PDF using WeasyPrint
                pdf = WeasyHTML(string=html).write_pdf()
                from io import BytesIO
                from flask import Response
                buffer = BytesIO(pdf)
                buffer.seek(0)
                return Response(
                    buffer,
                    mimetype='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename=invoice_{invoice.invoice_number}.pdf'}
                )
            else:
                # Return HTML that can be printed to PDF in browser
                return f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <title>Print Invoice</title>
                    <style>
                        @media print {{
                            .no-print {{ display: none; }}
                        }}
                        button {{ display: none; }}
                    </style>
                </head>
                <body>
                    <div class="no-print" style="text-align: center; margin-bottom: 20px;">
                        <button onclick="window.print()">🖨️ Print to PDF</button>
                        <button onclick="window.close()">Close</button>
                    </div>
                    {html}
                </body>
                </html>
                """
        except Exception as e:
            return f"Error: {str(e)}", 400

    print(f"\n🚀 Starting Web Invoice Generator on http://localhost:{port}")
    print(f"🌐 Open your browser and go to: http://localhost:{port}")
    print(f"📝 Features: Edit customer name, services, quantities, prices")
    print(f"📥 One-click PDF download available\n")
    app.run(host='0.0.0.0', port=port, debug=False)


def main():
    """Main entry point"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║       Website Services Invoice Builder v2.0                 ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Features:                                                   ║
║    ✓ Edit customer name, company, address, email            ║
║    ✓ Add/edit/remove services with quantities/prices        ║
║    ✓ Automatic total calculation (subtotal, tax, total)     ║
║    ✓ One-click HTML generation                              ║
║    ✓ PDF export via browser "Save as PDF"                   ║
║                                                              ║
║  Instructions:                                               ║
║    1. Navigate with numbered menu                           ║
║    2. Edit customer details                                   ║
║    3. Add your services (description, quantity, price, tax)     ║
║    4. Generate HTML -> Open in browser -> Save as PDF         ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

    builder = InvoiceBuilder()

    # Welcome message
    print("Welcome! Let's create your first invoice.\n")

    # Start with customer setup
    edit_customer(builder)
    manage_services(builder)

    # Start menu
    main_menu(builder)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Invoice Builder')
    parser.add_argument('--web', action='store_true', help='Start web server')
    parser.add_argument('--port', type=int, default=8000, help='Port for web server')
    args = parser.parse_args()

    if args.web:
        start_web_server(port=args.port)
    else:
        main()