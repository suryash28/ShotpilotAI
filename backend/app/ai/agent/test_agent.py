from backend.app.ai.agent.graph import run_agent


def run_test(user_input, state):
    print("\n" + "=" * 70)
    print("USER:", user_input)

    result = run_agent(
        user_input=user_input,
        user_id="1",
        previous_state=state
    )

    print("ASSISTANT:")
    print(result["response"])

    return result["state"]


def main():

    state = None

    # 1. Product recommendation using RAG
    state = run_test(
        "Recommend a laptop for programming and machine learning.",
        state
    )

    # 2. Select and add product
    state = run_test(
        "Add the ASUS VivoBook 15 to my cart.",
        state
    )

    # 3. Apply coupon
    state = run_test(
        "Apply coupon WELCOME10 to my cart.",
        state
    )

    # 4. Explicit checkout confirmation
    state = run_test(
        "Yes, confirm checkout and place the order.",
        state
    )

    # 5. Verify order/cart state
    state = run_test(
        "Show me my current cart.",
        state
    )


if __name__ == "__main__":
    main()