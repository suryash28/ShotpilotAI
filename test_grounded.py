import ast
import types
import re
from pathlib import Path

tree = ast.parse((Path(__file__).parent / "backend/app/ai/agent/graph.py").read_text(encoding="utf-8"))
names = {"_money", "_tool_error", "_catalog_lines", "_cart_text", "grounded_tool_response",
         "_last_user_text", "_catalog_or_transaction_intent", "_checkout_request"}
selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
module = ast.Module(body=selected, type_ignores=[])
calls = []
def get_cart_details(customer_id):
    calls.append(customer_id)
    return {"items": [], "cart_total": 0}
ns = {"re": re, "get_cart_details": get_cart_details}
exec(compile(module, "helpers", "exec"), ns)
render = ns["grounded_tool_response"]
def entry(tool, result):
    return {"tool": tool, "result": result}
def test_catalog():
    result = [{"id": 1, "name": "Test Laptop", "price": 50000}]
    text = render([entry("product_search", result)], {})
    assert "Test Laptop" in text and "50,000.00" in text
def test_empty_recommendation():
    text = render([entry("recommend_products", {"success": False, "recommendations": []})], {})
    assert "couldn't find" in text and "Laptop" not in text
def test_cart_error():
    text = render([entry("add_to_cart", {"error": "Insufficient stock."})], {})
    assert "failed" in text and "Insufficient stock" in text and "successfully" not in text
def test_cart_readback():
    calls.clear()
    text = render([entry("get_cart_details", {"items": [], "cart_total": 0}),
                   entry("add_to_cart", {"message": "Product added to cart successfully.", "cart_id": 1})], {"user_id": "7"})
    assert calls == ["7"] and "Your cart is empty." in text
def test_coupon_error():
    text = render([entry("apply_coupon", {"error": "Invalid coupon code."})], {})
    assert "not validated" in text
def test_checkout():
    assert ns["_checkout_request"]("Proceed to checkout")
    assert not ns["_checkout_request"]("How does checkout work?")
    text = render([entry("checkout_cart", {"success": False})], {})
    assert "No order was placed" in text
def test_rag_format():
    text = render([entry("semantic_product_search", [{"product_id": 1, "text": "Product Name:\nTest Phone\n\nDescription:\nExample\n\nCategory:\nSmartphones\n\nBase Price:\n₹25000"}])], {})
    assert "Test Phone" in text and "25,000.00" in text

def test_recommendation_delegates_to_constrained_retriever():
    source = (Path(__file__).parent / "backend/app/ai/rag/recommendations.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "recommend_products")
    seen = []
    def search(query, top_k):
        seen.append((query, top_k))
        return []
    namespace = {"semantic_search": search, "detect_category": lambda q: "Laptops"}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "recommendations", "exec"), namespace)
    result = namespace["recommend_products"]("gaming laptop under 50000", 3)
    assert seen == [("gaming laptop under 50000", 3)]
    assert result["success"] is False and result["recommendations"] == []


if __name__ == "__main__":
    import sys
    import traceback

    tests = sorted(
        (name, fn) for name, fn in globals().items()
        if name.startswith("test_") and callable(fn)
    )

    failed = 0

    for name, fn in tests:
        try:
            fn()
            print(f"PASS: {name}")
        except Exception:
            failed += 1
            print(f"FAIL: {name}")
            traceback.print_exc()

    print(f"\nTotal: {len(tests)}")
    print(f"Passed: {len(tests) - failed}")
    print(f"Failed: {failed}")

    sys.exit(1 if failed else 0)
