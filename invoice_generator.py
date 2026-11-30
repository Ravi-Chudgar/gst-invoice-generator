#!/usr/bin/env python3
"""
Invoice Generator for Website Services Business
Generates professional invoices with pre-defined format and automatic calculations
With Indian GST tax support (INR currency)
"""

from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

# Default company information (Indian format)
company_info_default = {
    'name': 'Website Services Co.',
    'address': '123 Web Dev Lane, Tech City, TC 12345',
    'email': 'billing@websiteservices.com',
    'phone': '+91 12345 67890',
    'website': 'www.websiteservices.com',
    'gstin': '27AABCCDDEEFFG',  # GSTIN in Indian format
    'tax_rate_type': 'gst'  # 'gst' for Indian GST or 'sales_tax'
}

# Indian GST rates (can be overridden per service)
INDIAN_GST_RATES = {
    'cgst_sgst_9': 0.09,  # 9% (4.5% CGST + 4.5% SGST)
    'cgst_sgst_18': 0.18,  # 18% (9% CGST + 9% SGST)
    'igst_18': 0.18,  # 18% IGST (for inter-state)
    'cgst_sgst_5': 0.05,  # 5% (2.5% CGST + 2.5% SGST)
    'cgst_sgst_12': 0.12  # 12% (6% CGST + 6% SGST)
}


@dataclass
class ServiceItem:
    """Represents a single service item on the invoice"""
    description: str
    quantity: int
    unit_price: Decimal
    tax_rate: Decimal = Decimal('0.0')
    tax_type: str = 'cgst_sgst'  # 'cgst_sgst' or 'igst' or 'none'

    @property
    def line_total(self) -> Decimal:
        return self.quantity * self.unit_price

    @property
    def line_tax(self) -> Decimal:
        return self.line_total * self.tax_rate

    @property
    def line_total_with_tax(self) -> Decimal:
        return self.line_total + self.line_tax

    @property
    def cgst_amount(self) -> Decimal:
        """CGST amount (half of tax for CGST/SGST split)"""
        if self.tax_type == 'igst':
            return Decimal('0')
        return self.line_tax / 2

    @property
    def sgst_amount(self) -> Decimal:
        """SGST amount (half of tax for CGST/SGST split)"""
        if self.tax_type == 'igst':
            return Decimal('0')
        return self.line_tax / 2

    @property
    def igst_amount(self) -> Decimal:
        """IGST amount (full tax for IGST)"""
        if self.tax_type == 'igst':
            return self.line_tax
        return Decimal('0')


@dataclass
class Customer:
    """Customer information"""
    name: str
    email: str
    address: str
    company: Optional[str] = None
    shop: Optional[str] = None
    contact_person: Optional[str] = None
    state: Optional[str] = None
    gstin: Optional[str] = None


@dataclass
class Invoice:
    """Invoice with all details"""
    invoice_number: str
    customer: Optional[Customer] = None
    service_items: List[ServiceItem] = field(default_factory=list)
    issue_date: str = field(default_factory=lambda: datetime.now().strftime('%Y-%m-%d'))
    due_date: Optional[str] = None
    payment_terms: str = "Net 30 days"
    notes: str = ""
    company_info: Dict[str, str] = field(default_factory=lambda: company_info_default.copy())

    @property
    def subtotal(self) -> Decimal:
        return sum(item.line_total for item in self.service_items)

    @property
    def total_tax(self) -> Decimal:
        return sum(item.line_tax for item in self.service_items)

    @property
    def total_cgst(self) -> Decimal:
        return sum(item.cgst_amount for item in self.service_items)

    @property
    def total_sgst(self) -> Decimal:
        return sum(item.sgst_amount for item in self.service_items)

    @property
    def total_igst(self) -> Decimal:
        return sum(item.igst_amount for item in self.service_items)

    @property
    def total_due(self) -> Decimal:
        return sum(item.line_total_with_tax for item in self.service_items)

    def add_service(self, description: str, quantity: int, unit_price: float,
                    tax_rate: float = 0.0, tax_type: str = 'cgst_sgst'):
        """Add a service item to the invoice"""
        item = ServiceItem(
            description=description,
            quantity=quantity,
            unit_price=Decimal(str(unit_price)),
            tax_rate=Decimal(str(tax_rate)),
            tax_type=tax_type
        )
        self.service_items.append(item)

    def calculate_totals(self) -> Dict[str, Decimal]:
        """Calculate all totals for the invoice"""
        return {
            'subtotal': self.subtotal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_tax': self.total_tax.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_cgst': self.total_cgst.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_sgst': self.total_sgst.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_igst': self.total_igst.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_due': self.total_due.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        }


class InvoiceFormatter:
    """Formats invoice for different output formats"""

    @staticmethod
    def format_decimal(value: Decimal, currency='INR') -> str:
        """Format decimal as currency string (default INR)"""
        if currency == 'INR':
            return f"₹{value:.2f}"
        return f"${value:.2f}"

    @staticmethod
    def generate_invoice_html(invoice: Invoice, currency: str = 'INR') -> str:
        """Generate HTML invoice with Indian GST format"""
        totals = invoice.calculate_totals()
        currency_symbol = '₹' if currency == 'INR' else '$'
        tax_label = 'GST Tax' if currency == 'INR' else 'Tax'

        # Build service rows with GST breakdown
        service_rows = ''
        for item in invoice.service_items:
            service_rows += f"""
                <tr>
                    <td>{item.description}</td>
                    <td style="text-align: center;">{item.quantity}</td>
                    <td style="text-align: right;">{InvoiceFormatter.format_decimal(item.unit_price, currency)}</td>
                    <td style="text-align: right;">{InvoiceFormatter.format_decimal(item.line_total, currency)}</td>
                </tr>"""

        # Calculate tax breakdown display
        has_gst = invoice.customer and invoice.customer.state and totals['total_tax'] > 0
        tax_breakdown_html = ''
        if has_gst:
            if totals['total_igst'] > 0:
                tax_breakdown_html = f"""
                <div class="tax-breakdown">
                    <div class="tax-row"><span>IGST @ 9%:</span><span>{InvoiceFormatter.format_decimal(totals['total_igst'], currency)}</span></div>
                </div>"""
            else:
                tax_breakdown_html = f"""
                <div class="tax-breakdown">
                    <div class="tax-row"><span>CGST @ 9%:</span><span>{InvoiceFormatter.format_decimal(totals['total_cgst'], currency)}</span></div>
                    <div class="tax-row"><span>SGST @ 9%:</span><span>{InvoiceFormatter.format_decimal(totals['total_sgst'], currency)}</span></div>
                </div>"""

        # GSTIN display
        gstin_display = ''
        if invoice.company_info.get('gstin'):
            gstin_display = f"""
                <div class="gstin-section">
                    <span class="gst-label">GSTIN:</span>
                    <span class="gstin-value">{invoice.company_info['gstin']}</span>
                </div>"""

        # Customer GSTIN display
        customer_gstin_display = ''
        if invoice.customer and invoice.customer.gstin:
            customer_gstin_display = f"""
                <div class="customer-gstin">
                    <span class="gst-label">Customer GSTIN:</span>
                    <span class="gstin-value">{invoice.customer.gstin}</span>
                </div>"""

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Invoice #{invoice.invoice_number}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .invoice-container {{
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header-section {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 40px;
        }}
        .company-info {{
            text-align: left;
        }}
        .company-name {{
            font-size: 28px;
            font-weight: bold;
            color: #2c3e50;
            margin: 0 0 10px 0;
        }}
        .company-details {{
            color: #7f8c8d;
            line-height: 1.6;
        }}
        .gstin-badge {{
            background: #4CAF50;
            color: white;
            padding: 5px 10px;
            border-radius: 5px;
            font-size: 12px;
            display: inline-block;
            margin-top: 5px;
        }}
        .gstin-section {{
            margin-top: 10px;
        }}
        .gstin-section .gst-label {{
            color: #7f8c8d;
            font-size: 14px;
        }}
        .gstin-section .gstin-value {{
            background: #f0f0f0;
            padding: 5px 15px;
            border-radius: 3px;
            font-family: monospace;
            font-size: 14px;
            margin-left: 10px;
        }}
        .customer-gstin {{
            margin-top: 5px;
            font-size: 14px;
        }}
        .invoice-title {{
            font-size: 36px;
            font-weight: bold;
            color: #34495e;
            margin: 0;
        }}
        .invoice-meta {{
            text-align: right;
            color: #7f8c8d;
        }}
        .invoice-meta p {{
            margin: 5px 0;
        }}
        .customer-section {{
            margin-bottom: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }}
        .customer-title {{
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        .customer-details p {{
            margin: 3px 0;
            color: #34495e;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
        }}
        th {{
            background: #34495e;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 15px;
            border-bottom: 1px solid #eee;
        }}
        tr:nth-child(even) {{
            background: #f8f9fa;
        }}
        .totals-section {{
            width: 100%;
            max-width: 400px;
            margin: 0 auto;
        }}
        .total-row {{
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #eee;
        }}
        .total-row.total {{
            border-top: 2px solid #34495e;
            font-weight: bold;
            font-size: 18px;
        }}
        .label {{
            color: #7f8c8d;
        }}
        .amount {{
            color: #2c3e50;
        }}
        .tax-breakdown {{
            margin-top: 10px;
            padding-left: 20px;
        }}
        .tax-row {{
            display: flex;
            justify-content: space-between;
            padding: 3px 0;
            color: #555;
        }}
        .notes-section {{
            margin-top: 30px;
            padding: 20px;
            background: #e8f4f8;
            border-radius: 8px;
            border-left: 4px solid #3498db;
        }}
        .notes-title {{
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        .notes-text {{
            color: #34495e;
            line-height: 1.6;
        }}
        .footer-section {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            color: #7f8c8d;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="invoice-container">
        <div class="header-section">
            <div class="company-info">
                <div class="company-name">{invoice.company_info['name']}</div>
                <div class="company-details">
                    <p>{invoice.company_info['address']}</p>
                    <p>Email: {invoice.company_info['email']}</p>
                    <p>Phone: {invoice.company_info['phone']}</p>
                    <p>Website: {invoice.company_info.get('website', '')}</p>
                </div>
                {gstin_display}
            </div>
            <div class="invoice-meta">
                <p class="invoice-title">TAX INVOICE</p>
                <p><strong>Invoice #:</strong> {invoice.invoice_number}</p>
                <p><strong>Invoice Date:</strong> {invoice.issue_date}</p>
                <p><strong>Due Date:</strong> {invoice.due_date or invoice.issue_date}</p>
                <p><strong>Place of Supply:</strong> {invoice.customer.state if invoice.customer else 'N/A'}</p>
            </div>
        </div>

        <div class="customer-section">
            <div class="customer-title">Billed To:</div>
            <div class="customer-details">
                <p><strong>{invoice.customer.name if invoice.customer else ''}</strong></p>
                {f'<p>{invoice.customer.company}</p>' if invoice.customer and invoice.customer.company else ''}
                {f'<p>{invoice.customer.contact_person}</p>' if invoice.customer and invoice.customer.contact_person else ''}
                <p>{invoice.customer.address if invoice.customer else ''}</p>
                <p>{invoice.customer.email if invoice.customer else ''}</p>
                {customer_gstin_display if invoice.customer and invoice.customer.gstin else ''}
            </div>
        </div>

        <table>
            <thead>
                <tr>
                    <th style="width: 50%;">Description of Services</th>
                    <th style="width: 10%; text-align: center;">Qty</th>
                    <th style="width: 15%; text-align: right;">Rate ({currency_symbol})</th>
                    <th style="width: 15%; text-align: right;">Amount ({currency_symbol})</th>
                </tr>
            </thead>
            <tbody>
                {service_rows}
            </tbody>
        </table>

        <div class="totals-section">
            <div class="total-row">
                <span class="label">Subtotal:</span>
                <span class="amount">{InvoiceFormatter.format_decimal(totals['subtotal'], currency)}</span>
            </div>
            {tax_breakdown_html}
            <div class="total-row total">
                <span class="amount">Total Tax ({tax_label}):</span>
                <span class="amount">{InvoiceFormatter.format_decimal(totals['total_tax'], currency)}</span>
            </div>
            <div class="total-row total">
                <span class="amount">Total Amount ({currency_symbol}):</span>
                <span class="amount">{InvoiceFormatter.format_decimal(totals['total_due'], currency)}</span>
            </div>
        </div>

        {f'<div class="notes-section"><div class="notes-title">Notes:</div><p class="notes-text">{invoice.notes}</p></div>' if invoice.notes else ''}

        <div class="footer-section">
            <p><strong>Tax Details:</strong> PAN: {invoice.company_info.get('pan', 'AAAAA1234A')}, GSTIN: {invoice.company_info.get('gstin', 'N/A')}</p>
            <p><strong>Powered by Website Services Invoice Generator</strong></p>
        </div>
    </div>
</body>
</html>
"""
        return html

    @staticmethod
    def generate_invoice_text(invoice: Invoice, currency: str = 'INR') -> str:
        """Generate plain text invoice with Indian GST format"""
        totals = invoice.calculate_totals()
        currency_symbol = '₹' if currency == 'INR' else '$'
        tax_label = 'GST Tax' if currency == 'INR' else 'Tax'

        lines = [
            "=" * 70,
            "TAX INVOICE".center(70),
            "=" * 70,
            "",
            f"Invoice #: {invoice.invoice_number}",
            f"Invoice Date: {invoice.issue_date}",
            f"Due Date: {invoice.due_date or invoice.issue_date}",
            f"Place of Supply: {invoice.customer.state if invoice.customer else 'N/A'}",
            "",
            "-" * 70,
            f"{'Billed To:':<15}",
            "-" * 70,
        ]

        if invoice.customer:
            lines.append(f"  {invoice.customer.name}")
            lines.append(f"  Company: {invoice.customer.company}" if invoice.customer.company else "")
            lines.append(f"  {invoice.customer.address}")
            lines.append(f"  Email: {invoice.customer.email}")
            if invoice.customer.gstin:
                lines.append(f"  GSTIN: {invoice.customer.gstin}")
        else:
            lines.append("  Customer information not available")

        lines.extend([
            "",
            "-" * 70,
            f"{invoice.company_info['name']}",
            f"{invoice.company_info['address']}",
            f"Email: {invoice.company_info['email']}",
            f"Phone: {invoice.company_info['phone']}",
            f"GSTIN: {invoice.company_info.get('gstin', 'N/A')}",
            "=" * 70,
            "",
            f"{'Description of Services':<45} {'Qty':>6} {'Rate':>10} {'Amount':>12}",
            "-" * 70,
        ])

        for item in invoice.service_items:
            desc = item.description[:43] + ".." if len(item.description) > 43 else item.description
            lines.append(
                f"{desc:<45} {item.quantity:>6} "
                f"{InvoiceFormatter.format_decimal(item.unit_price, currency):>10} "
                f"{InvoiceFormatter.format_decimal(item.line_total, currency):>12}"
            )

        lines.extend([
            "-" * 70,
            f"{'Subtotal:':<45} {InvoiceFormatter.format_decimal(totals['subtotal'], currency):>22}",
        ])

        if totals['total_igst'] > 0:
            lines.append(f"{'IGST @ 9%:':<45} {InvoiceFormatter.format_decimal(totals['total_igst'], currency):>22}")
        else:
            lines.append(f"{'CGST @ 9%:':<45} {InvoiceFormatter.format_decimal(totals['total_cgst'], currency):>22}")
            lines.append(f"{'SGST @ 9%:':<45} {InvoiceFormatter.format_decimal(totals['total_sgst'], currency):>22}")

        lines.extend([
            f"{'Total Tax:':<45} {InvoiceFormatter.format_decimal(totals['total_tax'], currency):>22}",
            f"{'Total Amount:':<45} {InvoiceFormatter.format_decimal(totals['total_due'], currency):>22}",
            "=" * 70,
        ])

        if invoice.notes:
            lines.extend([
                "",
                "Notes:",
                invoice.notes,
            ])

        lines.extend([
            "",
            "Thank you for your business!",
            "=" * 70,
        ])

        return "\n".join(lines)


class InvoiceManager:
    """Manages invoice creation and generation"""

    def __init__(self, company_info: Optional[Dict[str, str]] = None):
        self.company_info = company_info if company_info is not None else company_info_default.copy()
        self.invoices: Dict[str, Invoice] = {}
        self._next_invoice_num = 1

    def create_invoice(self, invoice_number: Optional[str] = None) -> Invoice:
        """Create a new invoice"""
        if invoice_number is None:
            invoice_number = f"INV-{datetime.now().strftime('%Y%m')}-{self._next_invoice_num:04d}"
            self._next_invoice_num += 1

        kwargs = {'invoice_number': invoice_number, 'customer': None, 'company_info': self.company_info.copy()}
        invoice = Invoice(**kwargs)
        self.invoices[invoice_number] = invoice
        return invoice

    def generate_html(self, invoice_number: str, output_path: Optional[str] = None) -> str:
        """Generate HTML invoice"""
        if invoice_number not in self.invoices:
            raise ValueError(f"Invoice {invoice_number} not found")

        invoice = self.invoices[invoice_number]
        html = InvoiceFormatter.generate_invoice_html(invoice)

        if output_path:
            with open(output_path, 'w') as f:
                f.write(html)

        return html

    def generate_text(self, invoice_number: str) -> str:
        """Generate text invoice"""
        if invoice_number not in self.invoices:
            raise ValueError(f"Invoice {invoice_number} not found")

        return InvoiceFormatter.generate_invoice_text(self.invoices[invoice_number])

    def save_html(self, invoice_number: str, filepath: str):
        """Save HTML invoice to file"""
        html = self.generate_html(invoice_number)
        with open(filepath, 'w') as f:
            f.write(html)

    def save_text(self, invoice_number: str, filepath: str):
        """Save text invoice to file"""
        text = self.generate_text(invoice_number)
        with open(filepath, 'w') as f:
            f.write(text)


def main():
    """Interactive invoice generator"""
    print("=" * 60)
    print("Website Services Invoice Generator")
    print("Indian GST Format (INR)")
    print("=" * 60)

    # Create invoice manager with company info
    manager = InvoiceManager()

    # Create new invoice
    invoice = manager.create_invoice()

    # Get customer details
    print("\n--- Customer Information ---")
    customer_name = input("Customer Name: ").strip()
    customer_email = input("Customer Email: ").strip()
    customer_address = input("Customer Address: ").strip()
    customer_company = input("Customer Company (optional): ").strip() or None
    customer_contact = input("Contact Person (optional): ").strip() or None
    customer_state = input("Customer State (for GST): ").strip() or "Maharashtra"
    customer_gstin = input("Customer GSTIN (optional): ").strip() or None

    invoice.customer = Customer(
        name=customer_name,
        email=customer_email,
        address=customer_address,
        company=customer_company,
        contact_person=customer_contact,
        state=customer_state,
        gstin=customer_gstin
    )

    # Get service details
    print("\n--- Service Items ---")
    print("Enter services (press ENTER with empty description to finish):")
    print("Tax Types: cgst_sgst (intra-state), igst (inter-state), none (no tax)")

    while True:
        description = input("\nService Description: ").strip()
        if not description:
            break

        try:
            quantity = int(input("Quantity: ").strip())
            unit_price = float(input("Unit Price (₹): ").strip())
            print("GST Rates: cgst_sgst_18 (18%), cgst_sgst_9 (9%), cgst_sgst_5 (5%), igst_18 (18%), none")
            tax_choice = input("Tax Type (default cgst_sgst_18): ").strip() or "cgst_sgst_18"
            tax_rate = INDIAN_GST_RATES.get(tax_choice, 0.18)
            tax_type = 'igst' if 'igst' in tax_choice else 'cgst_sgst'

            invoice.add_service(description, quantity, unit_price, tax_rate, tax_type)
        except ValueError as e:
            print(f"Invalid input: {e}. Please try again.")
            continue

    # Get additional invoice details
    print("\n--- Invoice Details ---")
    issue_date = input(f"Issue Date (default: {invoice.issue_date}): ").strip() or invoice.issue_date
    due_date = input("Due Date (optional): ").strip() or None
    payment_terms = input("Payment Terms (default: Net 30 days): ").strip() or "Net 30 days"
    notes = input("Notes (optional): ").strip() or ""

    invoice.issue_date = issue_date
    invoice.due_date = due_date
    invoice.payment_terms = payment_terms
    invoice.notes = notes

    # Display invoice summary
    totals = invoice.calculate_totals()

    print("\n" + "=" * 60)
    print("INVOICE SUMMARY")
    print("=" * 60)
    print(f"Invoice #: {invoice.invoice_number}")
    print(f"Customer: {invoice.customer.name}")
    print(f"Number of Items: {len(invoice.service_items)}")
    print(f"Subtotal: {InvoiceFormatter.format_decimal(totals['subtotal'])}")
    print(f"Total Tax (GST): {InvoiceFormatter.format_decimal(totals['total_tax'])}")
    if totals['total_igst'] > 0:
        print(f"  IGST: {InvoiceFormatter.format_decimal(totals['total_igst'])}")
    else:
        print(f"  CGST: {InvoiceFormatter.format_decimal(totals['total_cgst'])}")
        print(f"  SGST: {InvoiceFormatter.format_decimal(totals['total_sgst'])}")
    print(f"Total Due: {InvoiceFormatter.format_decimal(totals['total_due'])}")

    # Generate output
    print("\n--- Generate Invoice ---")
    print("1. Generate HTML Invoice")
    print("2. Print Text Invoice")

    choice = input("\nSelect option (1-2): ").strip()

    if choice == "1":
        filepath = input("Save to file (e.g., invoice.html): ").strip()
        if filepath:
            manager.save_html(invoice.invoice_number, filepath)
            print(f"\n✓ HTML invoice saved to: {filepath}")
        else:
            print("\n" + InvoiceFormatter.generate_invoice_html(invoice))
    elif choice == "2":
        filepath = input("Save to file (e.g., invoice.txt): ").strip()
        if filepath:
            manager.save_text(invoice.invoice_number, filepath)
            print(f"\n✓ Text invoice saved to: {filepath}")
        else:
            print("\n" + InvoiceFormatter.generate_invoice_text(invoice))


if __name__ == "__main__":
    main()