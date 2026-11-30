#!/usr/bin/env python3
"""
Web-based Invoice Generator
Provides a browser interface for creating and editing invoices
With one-click PDF export
"""

import json
import os
from datetime import datetime
from invoice_generator import (
    InvoiceManager, InvoiceFormatter, Customer,
    company_info_default
)

# Try to import web framework
try:
    from flask import Flask, request, jsonify, render_template_string
    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False

try:
    from weasyprint import HTML as WeasyHTML
    HAS_WEASYPRINT = True
except ImportError:
    HAS_WEASYPRINT = False

app = Flask(__name__) if HAS_FLASK else None

# Store company info
COMPANY_INFO = company_info_default.copy()

# HTML Templates
INDEX_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Invoice Generator</title>
    <style>
        * {
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        body {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            margin: 0;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            padding: 30px;
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #7f8c8d;
            margin-bottom: 30px;
        }
        .section {
            margin-bottom: 25px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #3498db;
        }
        .section h2 {
            color: #2c3e50;
            margin-top: 0;
            margin-bottom: 15px;
            font-size: 18px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 500;
            color: #34495e;
        }
        .form-group input, .form-group select, .form-group textarea {
            width: 100%;
            padding: 10px 12px;
            border: 2px solid #dcdfe6;
            border-radius: 6px;
            font-size: 14px;
            transition: border-color 0.3s;
        }
        .form-group input:focus, .form-group select:focus, .form-group textarea:focus {
            outline: none;
            border-color: #3498db;
        }
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
            transition: all 0.3s;
        }
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        .btn-success {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: white;
        }
        .btn-success:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(56, 239, 125, 0.4);
        }
        .btn-danger {
            background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
            color: white;
        }
        .service-list {
            margin-top: 10px;
        }
        .service-item {
            display: flex;
            gap: 10px;
            margin-bottom: 10px;
            background: white;
            padding: 15px;
            border-radius: 6px;
            border: 1px solid #eee;
        }
        .service-item input {
            flex: 1;
            padding: 8px;
        }
        .remove-service {
            background: #eb3349;
            color: white;
            border: none;
            width: 35px;
            height: 35px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 14px;
        }
        .totals {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            margin-top: 15px;
        }
        .total-row {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }
        .total-row:last-child {
            border-bottom: none;
        }
        .form-row {
            display: flex;
            gap: 15px;
        }
        .form-row .form-group {
            flex: 1;
        }
        .add-service-btn {
            background: #3498db;
            color: white;
            border: none;
            padding: 10px 15px;
            border-radius: 6px;
            cursor: pointer;
            margin-top: 10px;
        }
        #preview {
            margin-top: 20px;
        }
        #preview iframe {
            width: 100%;
            height: 600px;
            border: 1px solid #ddd;
            border-radius: 8px;
        }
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
            <button class="add-service-btn" onclick="addService()">+ Add Service</button>
        </div>

        <div class="section">
            <h2>💰 Totals (18% GST)</h2>
            <div class="totals">
                <div class="total-row">
                    <span>Subtotal:</span>
                    <span id="subtotal">₹0.00</span>
                </div>
                <div class="total-row">
                    <span>Tax (18%):</span>
                    <span id="tax">₹0.00</span>
                </div>
                <div class="total-row">
                    <span><strong>Total:</strong></span>
                    <span id="total"><strong>₹0.00</strong></span>
                </div>
            </div>
        </div>

        <div class="section">
            <h2>📄 Generate Invoice</h2>
            <div style="display: flex; gap: 15px; flex-wrap: wrap;">
                <button class="btn btn-success" onclick="generateAndDownload()">📥 Download PDF</button>
                <button class="btn btn-primary" onclick="generateHTML()">🌐 View HTML</button>
                <button class="btn btn-primary" onclick="saveAsJSON()">💾 Save JSON</button>
            </div>
        </div>

        <div id="preview" style="margin-top: 20px;"></div>
    </div>

    <script>
        let serviceCount = 1;

        function calculateTotals() {
            let subtotal = 0;

            document.querySelectorAll('.service-item').forEach(item => {
                const qty = parseFloat(item.querySelector('.qty').value) || 0;
                const price = parseFloat(item.querySelector('.price').value) || 0;
                const lineTotal = qty * price;
                subtotal += lineTotal;
            });

            // Calculate 18% GST
            const tax = subtotal * 0.18;
            const total = subtotal + tax;

            // Display simple totals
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
            else document.querySelector('.service-item:last-child').remove();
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
    if not HAS_FLASK:
        return "Flask is not installed. Install it with: pip install flask", 500
    return render_template_string(INDEX_TEMPLATE)

@app.route('/generate-html', methods=['POST'])
def generate_invoice_html():
    try:
        data = request.json

        # Create invoice
        invoice = InvoiceManager(COMPANY_INFO).create_invoice(data['customer']['name'] + '_inv')

        customer_state = data['customer'].get('state', 'Maharashtra')
        company_state = COMPANY_INFO.get('state', 'Maharashtra')

        invoice.customer = Customer(
            name=data['customer']['name'],
            email=data['customer']['email'],
            address=data['customer']['address'],
            company=data['customer'].get('company', ''),
            shop=data['customer'].get('shop', ''),
            contact_person=data['customer'].get('contact_person', ''),
            state=customer_state,
            gstin=data['customer'].get('gstin', '')
        )

        # Auto-determine tax type based on state comparison
        # Same state = CGST/SGST, Different state = IGST
        if customer_state == company_state:
            default_tax_type = 'cgst_sgst'
        else:
            default_tax_type = 'igst'

        for service in data.get('services', []):
            # Use provided tax_type or auto-determine based on state
            tax_type = service.get('tax_type') or default_tax_type
            invoice.add_service(
                service['description'],
                service['quantity'],
                service['unit_price'],
                service.get('tax_rate', 0.0),
                tax_type
            )

        # Generate and return HTML with INR currency
        return InvoiceFormatter.generate_invoice_html(invoice, currency='INR')
    except Exception as e:
        return f"Error: {str(e)}", 400

@app.route('/generate-pdf', methods=['POST'])
def generate_invoice_pdf():
    try:
        data = request.json

        # Create invoice
        invoice = InvoiceManager(COMPANY_INFO).create_invoice(data['customer']['name'] + '_inv')

        customer_state = data['customer'].get('state', 'Maharashtra')
        company_state = COMPANY_INFO.get('state', 'Maharashtra')

        invoice.customer = Customer(
            name=data['customer']['name'],
            email=data['customer']['email'],
            address=data['customer']['address'],
            company=data['customer'].get('company', ''),
            shop=data['customer'].get('shop', ''),
            contact_person=data['customer'].get('contact_person', ''),
            state=customer_state,
            gstin=data['customer'].get('gstin', '')
        )

        # Auto-determine tax type based on state comparison
        # Same state = CGST/SGST, Different state = IGST
        if customer_state == company_state:
            default_tax_type = 'cgst_sgst'
        else:
            default_tax_type = 'igst'

        for service in data.get('services', []):
            # Use provided tax_type or auto-determine based on state
            tax_type = service.get('tax_type') or default_tax_type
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

def run_web():
    """Run the web interface"""
    if not HAS_FLASK:
        print("❌ Flask is not installed!")
        print("📦 Install Flask: pip install flask")
        print("📦 Install WeasyPrint for PDF export: pip install weasyprint")
        return

    print(f"\n🚀 Starting Web Invoice Generator...")
    print(f"🌐 Open your browser and go to: http://localhost:5000")
    print(f"📝 Features: Edit customer name, services, quantities, prices")
    print(f"📥 One-click PDF download available\n")

    if HAS_WEASYPRINT:
        print("✅ WeasyPrint is installed - PDF export will work directly")
    else:
        print("⚠️  WeasyPrint not installed - will use browser print-to-PDF")
        print("   Install: pip install weasyprint")

    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    if len(os.sys.argv) > 1 and os.sys.argv[1] == '--web':
        run_web()
    else:
        print("""
╔══════════════════════════════════════════════════════════════╗
║       Website Services Invoice Generator - Web Mode         ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  Usage:                                                       ║
║    python web_invoice.py --web     Start web interface    ║
║                                                              ║
║  Web Interface Features:                                       ║
║    ✓ Edit customer name, company, address, email            ║
║    ✓ Add/edit/remove services                               ║
║    ✓ Edit quantities, prices, tax rates                     ║
║    ✓ Automatic total calculation                            ║
║    ✓ One-click PDF download                                 ║
║    ✓ HTML preview                                           ║
║                                                              ║
║  Requirements:                                                ║
║    pip install flask                                          ║
║    pip install weasyprint  (for PDF export)                  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """)
        print("\n💡 Run with --web to start the web interface")
        print("   Example: python web_invoice.py --web")