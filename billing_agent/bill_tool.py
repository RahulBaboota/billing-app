"""Simple billing tool for generating invoices from structured product data."""

import os
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List

from langchain_core.tools import tool


@tool
def generate_invoice(products: List[Dict[str, Any]]) -> str:
    """Generate an HTML invoice from a list of products.

    Args:
        products: List of products, each containing:
        - name: str (Product name)
        - quantity: int (Quantity)
        - mrp: float (MRP - Maximum Retail Price)
        - disc: float (Discount percentage)
        - rate: float (Discounted rate)
        - hsn_code: str (HSN code)
        - expiry: str (Expiry date)
        - batch_no: str (Batch number)

    Returns:
        str: HTML invoice string with calculated totals
    """
    try:
        if not products:
            return "Error: No products provided."

        # Load HTML template
        template_path = os.path.join(os.path.dirname(__file__), '..', 'billing_info', 'bill_template.html')
        with open(template_path, 'r') as f:
            template_content = f.read()

        # Calculate totals and generate product rows
        subtotal = Decimal('0')
        product_rows = []

        for product in products:
            # String fields
            name = str(product['name'])
            hsn_code = str(product['hsn_code'])
            expiry = str(product['expiry'])
            batch_no = str(product['batch_no'])

            # Integer field
            quantity = int(product['quantity'])

            # Float fields
            mrp = float(product['mrp'])
            disc = float(product.get('disc', 0))  # Default to 0% discount
            rate = float(product.get('rate', mrp))  # Default to MRP if no rate provided

            # Calculate rate from MRP and discount if not provided
            if 'rate' not in product:
                rate = mrp * (1 - disc / 100)

            total_price = float(quantity * rate)
            subtotal += Decimal(str(total_price))

            # Generate product row HTML
            product_rows.append(f"""
      <tr>
        <td>{name}</td>
        <td>{quantity}</td>
        <td>{hsn_code}</td>
        <td>{expiry}</td>
        <td>{batch_no}</td>
        <td>{mrp:.2f}</td>
        <td>{disc:.1f}</td>
        <td>{rate:.2f}</td>
        <td>{total_price:.2f}</td>
      </tr>""")

        # Grand total is just the subtotal (no GST)
        grand_total = subtotal

        # Generate invoice date in DD/MM/YYYY format to match template
        invoice_date = datetime.now().strftime("%d/%m/%Y")

        # Generate product rows HTML
        product_rows_html = '\n'.join(product_rows)

        # Insert product rows into the template
        invoice_html = template_content.replace(
            '      <!-- Product rows will be populated here -->',
            product_rows_html
        )

        # Replace only the placeholders that actually exist in the template
        replacements = {
            '{subtotal}': f"{float(subtotal):.2f}",
            '{grand_total}': f"{float(grand_total):.2f}",
            '28/09/2025': str(invoice_date)  # Replace the hardcoded date in the template
        }

        for placeholder, value in replacements.items():
            invoice_html = invoice_html.replace(placeholder, value)

        return invoice_html

    except Exception as e:
        return f"Error generating invoice: {str(e)}"
