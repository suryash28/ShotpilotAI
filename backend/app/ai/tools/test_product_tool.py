from backend.app.ai.tools.product_tools import add_to_cart

result = add_to_cart(
    customer_id="1",
    product_variant_id=1,
    quantity=1
)

print("\nNEW CART RESULT:")
print(result)