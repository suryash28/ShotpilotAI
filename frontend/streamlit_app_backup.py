import sys
import os

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


import streamlit as st

from backend.app.ai.agent.graph import run_agent


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ShopPilot-AI",
    page_icon="🛍️",
    layout="centered"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🛍️ ShopPilot-AI")

st.caption(
    "Your AI-powered Agentic E-Commerce Assistant"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Agent state
# This preserves:
# - conversation
# - coupon state
# - tool results
# - other agent information
if "agent_state" not in st.session_state:
    st.session_state.agent_state = None


# --------------------------------------------------
# WELCOME MESSAGE
# --------------------------------------------------

if not st.session_state.messages:

    st.info(
        "👋 Hi! I'm ShopPilot-AI. "
        "Tell me what product you're looking for."
    )


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(
            message["content"]
        )


# --------------------------------------------------
# USER INPUT
# --------------------------------------------------

user_input = st.chat_input(
    "What are you looking for?"
)


# --------------------------------------------------
# PROCESS USER MESSAGE
# --------------------------------------------------

if user_input:

    # ----------------------------------------------
    # Display user message
    # ----------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.chat_message("user"):

        st.markdown(user_input)


    # ----------------------------------------------
    # Run Agent
    # ----------------------------------------------

    try:

        result = run_agent(
            user_input=user_input,
            user_id="1",
            previous_state=st.session_state.agent_state
        )


        # ------------------------------------------
        # Extract response
        # ------------------------------------------

        assistant_response = result["response"]


        # ------------------------------------------
        # Save updated agent state
        # ------------------------------------------

        st.session_state.agent_state = result["state"]


    except Exception as e:

        assistant_response = (
            f"Sorry, something went wrong: {str(e)}"
        )


    # ----------------------------------------------
    # Display assistant response
    # ----------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_response
        }
    )


    with st.chat_message("assistant"):

        st.markdown(
            assistant_response
        )