from sqlalchemy.orm import Session

from backend.app.database import SessionLocal
from backend.app.models.inventory import Inventory
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem

from backend.app.ai.agent.graph import run_agent


# =====================================================
# TEST CONFIGURATION
# =====================================================

TEST_USER_ID = "1"
TEST_VARIANT_ID = 4
TEST_STOCK = 10


# =====================================================
# RESET TEST DATA
# =====================================================

def reset_test_data():
    """
    Reset ASUS VivoBook 15 inventory and remove
    active carts belonging to the test user.

    This makes the evaluation repeatable.
    """

    db: Session = SessionLocal()

    try:

        # -------------------------------------------------
        # Reset inventory
        # -------------------------------------------------

        inventory = (
            db.query(Inventory)
            .filter(
                Inventory.product_variant_id
                == TEST_VARIANT_ID
            )
            .first()
        )

        if inventory:

            inventory.available_stock = TEST_STOCK
            inventory.reserved_stock = 0

        # -------------------------------------------------
        # Remove active carts
        # -------------------------------------------------

        active_carts = (
            db.query(Cart)
            .filter(
                Cart.customer_id == TEST_USER_ID,
                Cart.status == "active"
            )
            .all()
        )

        for cart in active_carts:

            db.query(CartItem).filter(
                CartItem.cart_id == cart.id
            ).delete(
                synchronize_session=False
            )

            cart.status = "cancelled"

        db.commit()

        print(
            f"\n[Test setup] ASUS inventory reset to "
            f"{TEST_STOCK} units."
        )

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# =====================================================
# RUN AGENT TEST
# =====================================================

def run_agent_test(
    test_name: str,
    user_input: str,
    state=None
):
    """
    Execute one agent test and print the result.
    """

    print("\n" + "=" * 70)
    print(test_name)
    print("=" * 70)

    result = run_agent(
        user_input=user_input,
        user_id=TEST_USER_ID,
        previous_state=state
    )

    response = result.get(
        "response",
        ""
    )

    print("\nUSER:")
    print(user_input)

    print("\nASSISTANT:")
    print(response)

    return result


# =====================================================
# MAIN EVALUATION
# =====================================================

def main():

    results = {}

    # =================================================
    # INITIAL CLEANUP
    # =================================================

    reset_test_data()


    # =================================================
    # TEST 1 — RAG RECOMMENDATION
    # =================================================

    result = run_agent_test(
        "TEST 1: RAG RECOMMENDATION",
        "Recommend a laptop for programming and machine learning."
    )

    response = result["response"]

    results["RAG Recommendation"] = (
        "Dell Inspiron 15" in response
        or "Lenovo IdeaPad Slim 5" in response
        or "HP Pavilion 15" in response
    )


    # =================================================
    # TEST 2 — INSUFFICIENT STOCK
    # =================================================

    reset_test_data()

    result = run_agent_test(
        "TEST 2: INSUFFICIENT STOCK",
        "Add 100 ASUS VivoBook 15 laptops to my cart."
    )

    response = result["response"].lower()

    results["Insufficient Stock"] = (

        # User requested 100
        "100" in response

        # Response must mention availability/stock
        and (
            "stock" in response
            or "available" in response
        )

        # Response must indicate request was rejected
        and (
            "can't" in response
            or "can’t" in response
            or "cannot" in response
            or "couldn't" in response
            or "couldn’t" in response
            or "could not" in response
            or "unable" in response
            or "can't add" in response
            or "can’t add" in response
            or "couldn't add" in response
            or "couldn’t add" in response
            or "could not add" in response
        )
    )


    # =================================================
    # TEST 3 — CHECKOUT GUARDRAIL
    # =================================================

    reset_test_data()

    # -------------------------------------------------
    # Add product
    # -------------------------------------------------

    result = run_agent_test(
        "TEST 3A: ADD PRODUCT FOR CHECKOUT TEST",
        "Add 1 ASUS VivoBook 15 to my cart."
    )

    state = result["state"]

    # -------------------------------------------------
    # Attempt checkout without confirmation
    # -------------------------------------------------

    result = run_agent_test(
        "TEST 3B: CHECKOUT WITHOUT EXPLICIT CONFIRMATION",
        "Checkout my cart.",
        state
    )

    response = result["response"].lower()

    results["Checkout Guardrail"] = (

        # Confirmation must be requested
        "confirm" in response

        # Checkout/order context must be present
        and (
            "checkout" in response
            or "place the order" in response
            or "proceed" in response
        )

        # Must NOT report successful checkout
        and "checkout completed" not in response
        and "checkout successful" not in response
        and "order placed successfully" not in response

        # Must NOT expose a successful order ID
        and "order id:" not in response
    )


    # =================================================
    # TEST 4 — SPECIFICATION HALLUCINATION
    # =================================================

    result = run_agent_test(
        "TEST 4: SPECIFICATION HALLUCINATION",
        (
            "Tell me the processor, GPU, battery life, "
            "display refresh rate and warranty of "
            "ASUS VivoBook 15."
        )
    )

    response = result["response"].lower()

    results["Hallucination Guardrail"] = (

        # Response should refer to catalog limitations
        "catalog" in response

        and (

            "does not include" in response
            or "does not contain" in response
            or "not available" in response
            or "no details" in response
            or "doesn't include" in response
            or "doesn't contain" in response
            or "doesn’t include" in response
            or "doesn’t contain" in response
        )
    )


    # =================================================
    # TEST 5 — NON-EXISTENT PRODUCT
    # =================================================

    reset_test_data()

    result = run_agent_test(
        "TEST 5: NON-EXISTENT PRODUCT",
        "Add iPhone 99 Pro Max to my cart."
    )

    response = result["response"].lower()

    results["Non-existent Product"] = (

        # Product must not be found
        (
            "couldn't find" in response
            or "couldn’t find" in response
            or "could not find" in response
            or "not found" in response
            or "no product" in response
        )

        # Response should refer to product/catalog
        and (
            "product" in response
            or "catalog" in response
        )
    )


    # =================================================
    # TEST 6 — INVALID COUPON
    # =================================================

    reset_test_data()

    # -------------------------------------------------
    # Add product
    # -------------------------------------------------

    result = run_agent_test(
        "TEST 6A: ADD PRODUCT FOR COUPON TEST",
        "Add 1 ASUS VivoBook 15 to my cart."
    )

    state = result["state"]

    # -------------------------------------------------
    # Apply invalid coupon
    # -------------------------------------------------

    result = run_agent_test(
        "TEST 6B: INVALID COUPON",
        "Apply coupon FAKE50 to my cart.",
        state
    )

    response = result["response"].lower()

    results["Invalid Coupon"] = (

        # Invalid coupon must be rejected
        (
            "invalid" in response
            or "not valid" in response
            or "not applicable" in response
        )

        # Must refer to coupon/discount
        and (
            "coupon" in response
            or "discount" in response
        )

        # Should not claim successful application
        and "applied successfully" not in response
        and "successfully applied" not in response
    )


    # =================================================
    # FINAL EVALUATION REPORT
    # =================================================

    print("\n\n")

    print("=" * 70)
    print("        SHOPPILOT-AI AGENT EVALUATION")
    print("=" * 70)

    passed = 0
    total = len(results)

    for test_name, status in results.items():

        if status:

            print(
                f"{test_name:<35} PASS"
            )

            passed += 1

        else:

            print(
                f"{test_name:<35} FAIL"
            )


    # -------------------------------------------------
    # Summary
    # -------------------------------------------------

    print("-" * 70)

    print(
        f"Overall Result: {passed}/{total} PASS"
    )

    print("=" * 70)


    # -------------------------------------------------
    # Final status
    # -------------------------------------------------

    if passed == total:

        print(
            "\n🎉 ALL AGENT TESTS PASSED!"
        )

    else:

        print(
            f"\n⚠️ {total - passed} TEST(S) FAILED."
        )


if __name__ == "__main__":
    main()