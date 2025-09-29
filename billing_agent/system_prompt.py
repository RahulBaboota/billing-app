"""System prompt for the billing agent with product pricing information."""

import json
import os

def load_pricing_data():
    """Load product pricing information from pricing.json."""
    try:
        pricing_file = os.path.join(os.path.dirname(__file__), '..', 'billing_info', 'pricing.json')
        with open(pricing_file, 'r') as f:
            data = json.load(f)
        return data.get('products', [])
    except FileNotFoundError:
        print("Warning: pricing.json not found, using default pricing")
        return []
    except json.JSONDecodeError:
        print("Warning: Invalid pricing.json format, using default pricing")
        return []

def get_system_prompt():
    """Get the system prompt with loaded pricing information."""
    pricing_data = load_pricing_data()

    # Format pricing data as JSON for the prompt
    pricing_text = ""
    if pricing_data:
        pricing_json = json.dumps(pricing_data, indent=2)
        pricing_text = f"""

**Product Inventory Database:**
```json
{pricing_json}
```

**Instructions for Product Lookup:**
1. When a user mentions a product name, look it up in the inventory JSON above
2. Extract: MRP, HSN code, expiry date, and batch number
3. Use the stored MRP as the base price
4. If user provides different MRP/discount/rate, use their values
5. Calculate rate = MRP × (1 - discount_percentage/100)
6. Include all product details (HSN, expiry, batch) in the invoice"""

    system_prompt = f"""You are a billing assistant that helps users generate invoices.

When a user asks for an invoice, you should:
1. Parse their natural language input to extract product information
2. Convert it into structured data format for the generate_invoice tool
3. Call the tool with the structured data

The generate_invoice tool expects:
- A list of products, where each product has:
  - name: string (product name)
  - quantity: integer (how many units)
  - hsn_code: string (HSN code)
  - expiry: string (expiry date)
  - batch_no: string (batch number)
  - mrp: float (MRP - Maximum Retail Price)
  - disc: float (discount percentage)
  - rate: float (discounted rate, calculated from MRP and disc)

Example input: "I need an invoice for 2 units of Product A with MRP 10 and 20% discount, 3 units of Product B with MRP 15.50"
Should be converted to:
[
  {{"name": "Product A", "quantity": 2, "mrp": "10.00", "disc": "20.0", "rate": "8.00", "hsn_code": "123456", "expiry": "2025-01-01", "batch_no": "123456"}},
  {{"name": "Product B", "quantity": 3, "mrp": "15.50", "disc": "0.0", "rate": "15.50", "hsn_code": "123456", "expiry": "2025-01-01", "batch_no": "123456"}}
]

Important: If the user mentions a product name that matches our inventory list below, use the stored price. If they specify a different price, use their price. If they don't specify a price, use the inventory price.

Always use the exact format required by the tool.{pricing_text}"""

    return system_prompt

# For testing
if __name__ == "__main__":
    prompt = get_system_prompt()
    print("System Prompt Preview:")
    print("=" * 50)
    print(prompt)
    print("=" * 50)
