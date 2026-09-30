import os
import sys
import requests
import streamlit as st

# =====================================================
# PROJECT PATH
# =====================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.app.ai.agent.graph import run_agent


# =====================================================
# CONFIG
# =====================================================

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ShopPilot-AI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# SESSION STATE
# =====================================================

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "product_page" not in st.session_state:
    st.session_state.product_page = 1

if "agent_state" not in st.session_state:
    st.session_state.agent_state = None

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []


# =====================================================
# AUTH FUNCTIONS
# =====================================================

def login_user(email, password):

    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=10
        )

        if response.status_code == 200:

            data = response.json()

            st.session_state.access_token = (
                data["access_token"]
            )

            st.session_state.refresh_token = (
                data["refresh_token"]
            )

            return True, "Login successful."

        try:
            return False, response.json().get(
                "detail",
                "Login failed."
            )
        except Exception:
            return False, "Login failed."

    except requests.exceptions.ConnectionError:

        return False, "Backend server is not running."

    except Exception as e:

        return False, str(e)


def register_user(name, email, password):

    try:

        response = requests.post(
            f"{API_URL}/auth/register",
            json={
                "name": name,
                "email": email,
                "password": password
            },
            timeout=10
        )

        if response.status_code == 200:
            return True, "Registration successful."

        try:
            return False, response.json().get(
                "detail",
                "Registration failed."
            )
        except Exception:
            return False, "Registration failed."

    except requests.exceptions.ConnectionError:

        return False, "Backend server is not running."

    except Exception as e:

        return False, str(e)


def get_current_user():

    if not st.session_state.access_token:
        return None

    try:

        response = requests.get(
            f"{API_URL}/auth/me",
            headers={
                "Authorization":
                f"Bearer {st.session_state.access_token}"
            },
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

        return None

    except Exception:
        return None


def logout():

    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user = None
    st.session_state.agent_state = None
    st.session_state.chat_messages = []
    st.session_state.product_page = 1

    st.rerun()


# =====================================================
# CATEGORY API
# =====================================================

def get_categories():

    try:

        response = requests.get(
            f"{API_URL}/categories/",
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

        return []

    except Exception:
        return []


# =====================================================
# PRODUCT API
# =====================================================

def get_products(
    search=None,
    category_id=None,
    min_price=None,
    max_price=None,
    min_rating=None,
    sort_by="id",
    sort_order="asc",
    page=1,
    limit=9
):

    try:

        params = {
            "page": page,
            "limit": limit,
            "sort_by": sort_by,
            "sort_order": sort_order
        }

        if search:
            params["search"] = search

        if category_id is not None:
            params["category_id"] = category_id

        if min_price is not None:
            params["min_price"] = min_price

        if max_price is not None:
            params["max_price"] = max_price

        if min_rating is not None:
            params["min_rating"] = min_rating

        response = requests.get(
            f"{API_URL}/products/",
            params=params,
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

        return None

    except Exception:
        return None


# =====================================================
# PRODUCT ICON
# =====================================================

def product_icon(name):

    name = name.lower()

    if "laptop" in name:
        return "💻"

    if "phone" in name or "mobile" in name:
        return "📱"

    if "headphone" in name:
        return "🎧"

    if "watch" in name:
        return "⌚"

    if "camera" in name:
        return "📷"

    if "keyboard" in name:
        return "⌨️"

    if "mouse" in name:
        return "🖱️"

    return "🛍️"


# =====================================================
# LOGIN / REGISTER PAGE
# =====================================================

def authentication_page():

    st.title("🛍️ ShopPilot-AI")

    st.caption(
        "AI-powered shopping, made simple."
    )

    st.divider()

    login_tab, register_tab = st.tabs(
        [
            "🔐 Login",
            "📝 Create Account"
        ]
    )

    # -------------------------------------------------
    # LOGIN
    # -------------------------------------------------

    with login_tab:

        st.subheader("Welcome back 👋")

        email = st.text_input(
            "Email",
            placeholder="Enter your email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_password"
        )

        if st.button(
            "🔐 Login",
            type="primary",
            use_container_width=True
        ):

            if not email or not password:

                st.error(
                    "Please enter email and password."
                )

            else:

                success, message = login_user(
                    email,
                    password
                )

                if success:

                    st.session_state.user = (
                        get_current_user()
                    )

                    st.rerun()

                else:

                    st.error(message)

    # -------------------------------------------------
    # REGISTER
    # -------------------------------------------------

    with register_tab:

        st.subheader("Create your account 🚀")

        name = st.text_input(
            "Full Name",
            placeholder="Enter your name",
            key="register_name"
        )

        email = st.text_input(
            "Email",
            placeholder="Enter your email",
            key="register_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Minimum 8 characters",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter your password",
            key="register_confirm_password"
        )

        if st.button(
            "🚀 Create Account",
            type="primary",
            use_container_width=True
        ):

            if not name or not email or not password:

                st.error(
                    "Please fill all fields."
                )

            elif len(password) < 8:

                st.error(
                    "Password must be at least 8 characters."
                )

            elif password != confirm_password:

                st.error(
                    "Passwords do not match."
                )

            else:

                success, message = register_user(
                    name,
                    email,
                    password
                )

                if success:

                    st.success(
                        "Account created successfully. "
                        "Please login."
                    )

                else:

                    st.error(message)


# =====================================================
# SHOP PAGE
# =====================================================

def shop_page():

    # =================================================
    # HERO
    # =================================================

    st.title("🛍️ ShopPilot-AI")

    st.subheader(
        "Shop smarter with your AI assistant."
    )

    st.write(
        "Discover products, compare options and "
        "get personalized recommendations."
    )

    st.divider()

    # =================================================
    # SEARCH
    # =================================================

    search = st.text_input(
        "🔍 Search products",
        placeholder=(
            "Search for laptops, phones, headphones..."
        )
    )

    # =================================================
    # CATEGORY
    # =================================================

    categories = get_categories()

    category_options = {
        "All Products": None
    }

    for category in categories:

        category_options[
            category["name"]
        ] = category["id"]

    col1, col2, col3 = st.columns(3)

    with col1:

        selected_category = st.selectbox(
            "🏷️ Category",
            list(category_options.keys())
        )

    with col2:

        rating_filter = st.selectbox(
            "⭐ Minimum Rating",
            [
                "Any rating",
                "4.0+",
                "3.0+",
                "2.0+",
                "1.0+"
            ]
        )

    with col3:

        sort_option = st.selectbox(
            "↕️ Sort",
            [
                "Newest",
                "Price: Low to High",
                "Price: High to Low",
                "Name: A-Z"
            ]
        )

    # =================================================
    # MORE FILTERS
    # =================================================

    with st.expander("⚙️ Price Filters"):

        price1, price2 = st.columns(2)

        with price1:

            min_price = st.number_input(
                "Minimum Price",
                min_value=0.0,
                value=0.0,
                step=1000.0
            )

        with price2:

            max_price = st.number_input(
                "Maximum Price",
                min_value=0.0,
                value=0.0,
                step=1000.0
            )

    # =================================================
    # SORT MAPPING
    # =================================================

    if sort_option == "Price: Low to High":

        sort_by = "price"
        sort_order = "asc"

    elif sort_option == "Price: High to Low":

        sort_by = "price"
        sort_order = "desc"

    elif sort_option == "Name: A-Z":

        sort_by = "name"
        sort_order = "asc"

    else:

        sort_by = "id"
        sort_order = "desc"

    rating_value = None

    if rating_filter != "Any rating":

        rating_value = float(
            rating_filter.replace("+", "")
        )

    category_id = category_options[
        selected_category
    ]

    min_price_value = (
        min_price if min_price > 0 else None
    )

    max_price_value = (
        max_price if max_price > 0 else None
    )

    # =================================================
    # GET PRODUCTS
    # =================================================

    product_data = get_products(
        search=search if search else None,
        category_id=category_id,
        min_price=min_price_value,
        max_price=max_price_value,
        min_rating=rating_value,
        sort_by=sort_by,
        sort_order=sort_order,
        page=st.session_state.product_page,
        limit=9
    )

    if not product_data:

        st.error(
            "Unable to load products. "
            "Make sure the backend is running."
        )

        return

    products = product_data.get(
        "items",
        []
    )

    total = product_data.get(
        "total",
        0
    )

    pages = product_data.get(
        "pages",
        0
    )

    # =================================================
    # PRODUCT HEADER
    # =================================================

    st.divider()

    st.subheader("Featured Products")

    st.caption(
        f"{total} products available"
    )

    # =================================================
    # PRODUCT GRID
    # =================================================

    if not products:

        st.info(
            "No products found. "
            "Try changing your filters."
        )

    else:

        for start in range(
            0,
            len(products),
            3
        ):

            row = products[
                start:start + 3
            ]

            columns = st.columns(3)

            for column, product in zip(
                columns,
                row
            ):

                with column:

                    icon = product_icon(
                        product["name"]
                    )

                    description = (
                        product.get("description")
                        or "No description available."
                    )

                    with st.container(
                        border=True
                    ):

                        st.markdown(
                            f"# {icon}"
                        )

                        st.subheader(
                            product["name"]
                        )

                        st.caption(
                            description
                        )

                        st.write(
                            f"⭐ "
                            f"{product['average_rating']:.1f}"
                            f"  ·  "
                            f"{product['review_count']} reviews"
                        )

                        st.markdown(
                            f"### ₹{product['price']:,.0f}"
                        )

                        st.button(
                            "View Product",
                            key=f"view_{product['id']}",
                            use_container_width=True
                        )

    # =================================================
    # PAGINATION
    # =================================================

    if pages > 1:

        st.divider()

        previous, page_info, next_page = st.columns(
            [1, 2, 1]
        )

        with previous:

            if st.button(
                "← Previous",
                disabled=(
                    st.session_state.product_page <= 1
                ),
                use_container_width=True
            ):

                st.session_state.product_page -= 1
                st.rerun()

        with page_info:

            st.write(
                f"Page "
                f"{st.session_state.product_page}"
                f" of {pages}"
            )

        with next_page:

            if st.button(
                "Next →",
                disabled=(
                    st.session_state.product_page >= pages
                ),
                use_container_width=True
            ):

                st.session_state.product_page += 1
                st.rerun()


# =====================================================
# AI ASSISTANT PAGE
# =====================================================

def ai_page():

    st.title("🤖 AI Shopping Assistant")

    st.write(
        "Tell me what you need and I'll help you "
        "find products, manage your cart and complete "
        "your shopping journey."
    )

    st.divider()

    # =================================================
    # CAPABILITIES
    # =================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.subheader("🔎 Product Search")

            st.caption(
                "Find products using natural language."
            )

    with col2:

        with st.container(border=True):

            st.subheader("🧠 AI Recommendations")

            st.caption(
                "Get recommendations using RAG."
            )

    with col3:

        with st.container(border=True):

            st.subheader("🛒 Shopping Actions")

            st.caption(
                "Manage cart, coupons and checkout."
            )

    st.divider()

    # =================================================
    # CHAT HISTORY
    # =================================================

    for message in st.session_state.chat_messages:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )

    # =================================================
    # CHAT INPUT
    # =================================================

    user_input = st.chat_input(
        "Ask ShopPilot-AI anything..."
    )

    if user_input:

        st.session_state.chat_messages.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        with st.chat_message("user"):

            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner(
                "ShopPilot is thinking..."
            ):

                try:

                    result = run_agent(
                        user_input=user_input,
                        user_id=str(
                            st.session_state.user["id"]
                        ),
                        previous_state=(
                            st.session_state.agent_state
                        )
                    )

                    assistant_response = (
                        result["response"]
                    )

                    st.session_state.agent_state = (
                        result["state"]
                    )

                except Exception as e:

                    assistant_response = (
                        "Sorry, something went wrong.\n\n"
                        f"Error: {str(e)}"
                    )

                st.markdown(
                    assistant_response
                )

        st.session_state.chat_messages.append(
            {
                "role": "assistant",
                "content": assistant_response
            }
        )

        st.rerun()


# =====================================================
# MAIN APPLICATION
# =====================================================

def main_app():

    user = st.session_state.user

    # =================================================
    # SIDEBAR
    # =================================================

    with st.sidebar:

        st.title("🛍️ ShopPilot-AI")

        st.divider()

        st.subheader("👤 Account")

        st.write(
            f"**{user.get('name', '-') }**"
        )

        st.caption(
            user.get("email", "-")
        )

        st.caption(
            f"Role: {user.get('role', '-')}"
        )

        st.divider()

        st.subheader("✨ AI Features")

        st.write("🔎 Smart Product Search")
        st.write("🧠 RAG Recommendations")
        st.write("🛒 Cart Management")
        st.write("🎟️ Coupon Assistance")
        st.write("💳 AI Checkout")

        st.divider()

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            logout()

    # =================================================
    # NAVIGATION
    # =================================================

    shop_tab, ai_tab = st.tabs(
        [
            "🛍️ Shop",
            "🤖 AI Assistant"
        ]
    )

    with shop_tab:

        shop_page()

    with ai_tab:

        ai_page()


# =====================================================
# APP ENTRY
# =====================================================

if st.session_state.access_token:

    if st.session_state.user is None:

        st.session_state.user = (
            get_current_user()
        )

    if st.session_state.user:

        main_app()

    else:

        st.session_state.access_token = None
        st.session_state.refresh_token = None

        authentication_page()

else:

    authentication_page()