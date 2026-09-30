from backend.app.ai.agent.graph import run_agent


def main():

    state = None

    print("=" * 70)
    print("TEST 5: INVALID COUPON")
    print("=" * 70)

    # Add product first
    user_input = "Add 1 ASUS VivoBook 15 to my cart."

    result = run_agent(
        user_input=user_input,
        user_id="1",
        previous_state=state
    )

    state = result["state"]

    print("\nUSER:")
    print(user_input)

    print("\nASSISTANT:")
    print(result["response"])

    # Apply invalid coupon
    user_input = "Apply coupon FAKE50 to my cart."

    result = run_agent(
        user_input=user_input,
        user_id="1",
        previous_state=state
    )

    print("\nUSER:")
    print(user_input)

    print("\nASSISTANT:")
    print(result["response"])


if __name__ == "__main__":
    main()