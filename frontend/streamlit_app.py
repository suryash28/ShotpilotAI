import os
import sys
import requests
import streamlit as st

from streamlit_float import float_init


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
    initial_sidebar_state="collapsed"
)

float_init()


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "access_token": None,
    "refresh_token": None,
    "user": None,
    "product_page": 1,
    "agent_state": None,
    "chat_messages": [],
    "ai_open": False,
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# GLOBAL CSS
# =====================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #f8fafc;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 1rem;
        padding-bottom: 4rem;
    }

    /* HEADER */

    .top-brand {
        font-size: 30px;
        font-weight: 800;
        letter-spacing: -1px;
    }

    .top-brand-blue {
        color: #1677ff;
    }

    .muted {
        color: #64748b;
    }

    /* HERO */

    .hero-title {
        font-size: 48px;
        line-height: 1.05;
        font-weight: 800;
        color: #0f172a;
    }

    .hero-blue {
        color: #1677ff;
    }

    /* PRODUCT */

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 18px;
        border-color: #e2e8f0;
        background: white;
    }

    /* BUTTONS */

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
    }

    /* SEARCH */

    div[data-testid="stTextInput"] input {
        border-radius: 12px;
    }

    /* CHAT */

    .ai-title {
        font-size: 24px;
        font-weight: 800;
    }

    /* FLOATING AREA */

    .floating-ai {
        width: 360px;
        max-width: 90vw;
        background: white;
        border-radius: 18px;
        padding: 18px;
        box-shadow:
            0 15px 45px rgba(15, 23, 42, 0.20);
        border: 1px solid #e2e8f0;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# AUTH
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

    for key in [
        "access_token",
        "refresh_token",
        "user",
        "agent_state",
        "chat_messages",
        "ai_open"
    ]:

        if key in st.session_state:

            if key == "chat_messages":
                st.session_state[key] = []

            else:
                st.session_state[key] = None

    st.rerun()


# =====================================================
# CATEGORIES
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
# PRODUCTS
# =====================================================

def get_products(
    search=None,
    category_id=None,
    min_price=None,
    max_price=None,
    min_rating=None,
    sort_by="id",
    sort_order="desc",
    page=1,
    limit=8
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

#=====================================================
#get or create cart
#=====================================================

def get_or_create_cart():

    headers = {
        "Authorization":
        f"Bearer {st.session_state.access_token}"
    }

    try:

        # First check existing carts
        response = requests.get(
            f"{API_URL}/carts/",
            headers=headers,
            timeout=10
        )

        if response.status_code != 200:
            return None

        carts = response.json()

        # Find active cart
        for cart in carts:

            if cart.get("status") == "active":
                return cart["id"]

        # No active cart → create one
        response = requests.post(
            f"{API_URL}/carts/",
            headers=headers,
            json={},
            timeout=10
        )

        if response.status_code in [200, 201]:

            return response.json()["id"]

        return None

    except Exception:

        return None
#======================================================
# add to cart function
#======================================================
def add_product_to_cart(
    product_id,
    quantity=1
):

    headers = {
        "Authorization":
        f"Bearer {st.session_state.access_token}"
    }

    try:

        # Get product details from AI tool
        # We need its variant ID
        response = requests.get(
            f"{API_URL}/products/{product_id}",
            headers=headers,
            timeout=10
        )

        if response.status_code != 200:

            return False, "Product not found."

        product = response.json()

        # ProductResponse currently does not expose
        # variant information, so this frontend
        # cannot safely guess a variant ID.
        return False, (
            "Product variant selection is required."
        )

    except Exception as e:

        return False, str(e)

# =====================================================
# PRODUCT ICON
# =====================================================

def product_icon(name):

    name = name.lower()

    if "laptop" in name:
        return "💻"

    if "phone" in name or "mobile" in name:
        return "📱"

    if "headphone" in name or "audio" in name:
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
# LOGIN PAGE
# =====================================================

def authentication_page():

    st.write("")

    st.title("🛍️ ShopPilot-AI")

    st.caption(
        "AI-powered shopping, made simple."
    )

    st.divider()

    login, register = st.tabs(
        [
            "🔐 Login",
            "📝 Create Account"
        ]
    )

    with login:

        st.subheader("Welcome back 👋")

        email = st.text_input(
            "Email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button(
            "Login",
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

    with register:

        st.subheader("Create your account 🚀")

        name = st.text_input(
            "Full Name",
            key="register_name"
        )

        email = st.text_input(
            "Email",
            key="register_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        confirm = st.text_input(
            "Confirm Password",
            type="password",
            key="register_confirm_password"
        )

        if st.button(
            "Create Account",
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

            elif password != confirm:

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
                        "Account created. Please login."
                    )

                else:

                    st.error(message)


# =====================================================
# AI AGENT
# =====================================================

def ask_agent(user_input):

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

        st.session_state.agent_state = (
            result["state"]
        )

        return result["response"]

    except Exception as e:

        return (
            "Sorry, something went wrong.\n\n"
            f"{str(e)}"
        )


# =====================================================
# FLOATING AI ASSISTANT
# =====================================================

def floating_ai():

    container = st.container()

    with container:

        if st.session_state.ai_open:

            st.markdown(
                "### 🤖 ShopPilot-AI"
            )

            st.caption(
                "Your AI shopping assistant"
            )

            st.divider()

            if not st.session_state.chat_messages:

                st.info(
                    "👋 Hi! I'm ShopPilot-AI.\n\n"
                    "I can help you find products, "
                    "give recommendations, manage your "
                    "cart, apply coupons and checkout."
                )

            for message in (
                st.session_state.chat_messages
            ):

                with st.chat_message(
                    message["role"]
                ):

                    st.markdown(
                        message["content"]
                    )

            prompt = st.chat_input(
                "Ask me anything..."
            )

            if prompt:

                st.session_state.chat_messages.append(
                    {
                        "role": "user",
                        "content": prompt
                    }
                )

                response = ask_agent(prompt)

                st.session_state.chat_messages.append(
                    {
                        "role": "assistant",
                        "content": response
                    }
                )

                st.rerun()

            if st.button(
                "✕ Close Assistant",
                use_container_width=True
            ):

                st.session_state.ai_open = False
                st.rerun()

        else:

            if st.button(
                "🤖",
                key="floating_ai_button",
                help="Open ShopPilot-AI"
            ):

                st.session_state.ai_open = True
                st.rerun()

    container.float(
        """
        position: fixed;
        right: 28px;
        bottom: 28px;
        z-index: 999999;
        """
    )


# =====================================================
# SHOP PAGE
# =====================================================

def shop_page():

    # -------------------------------------------------
    # NAVBAR
    # -------------------------------------------------

    nav1, nav2, nav3, nav4 = st.columns(
        [3, 4, 1, 1]
    )

    with nav1:

        st.markdown(
            "## 🛍️ ShopPilot-**AI**"
        )

    with nav2:

        search = st.text_input(
            "Search",
            placeholder=(
                "Search products, brands, or ask AI..."
            ),
            label_visibility="collapsed"
        )

    with nav3:

        st.button(
            "🛒 Cart",
            use_container_width=True
        )

    with nav4:

        st.button(
            "👤 Account",
            use_container_width=True
        )

    st.divider()

    # -------------------------------------------------
    # HERO
    # -------------------------------------------------

    hero_left, hero_right = st.columns(
        [1.2, 1]
    )

    with hero_left:

        st.caption(
            "✨ AI-POWERED SHOPPING"
        )

        st.markdown(
            """
            # Shop smarter with
            # **ShopPilot-AI**
            """
        )

        st.write(
            "Discover products, get personalized "
            "recommendations and enjoy a smarter "
            "shopping experience."
        )

        if st.button(
            "Explore Products →",
            type="primary"
        ):

            st.session_state.product_page = 1
            st.rerun()

    with hero_right:

        st.markdown(
            """
            ### 💻  📱  🎧  ⌚

            **Smarter Shopping**
            
            Find • Compare • Buy
            """
        )

    st.divider()

    # -------------------------------------------------
    # CATEGORY SHORTCUTS
    # -------------------------------------------------

    st.subheader("Shop by Category")

    categories = get_categories()

    category_icons = [
        "💻",
        "📱",
        "🎧",
        "⌚",
        "📷",
        "🎮",
        "🖥️",
        "⌨️"
    ]

    if categories:

        category_columns = st.columns(
            min(8, len(categories))
        )

        for index, category in enumerate(
            categories[:8]
        ):

            with category_columns[index]:

                st.button(
                    f"{category_icons[index % len(category_icons)]}\n"
                    f"{category['name']}",
                    use_container_width=True,
                    key=f"category_{category['id']}"
                )

    st.divider()

    # -------------------------------------------------
    # PRODUCT FILTERS
    # -------------------------------------------------

    st.subheader("Featured Products")

    category_options = {
        "All": None
    }

    for category in categories:

        category_options[
            category["name"]
        ] = category["id"]

    filter1, filter2, filter3 = st.columns(
        [2, 1, 1]
    )

    with filter1:

        selected_category = st.selectbox(
            "Category",
            list(category_options.keys())
        )

    with filter2:

        rating = st.selectbox(
            "Rating",
            [
                "Any",
                "4.0+",
                "3.0+",
                "2.0+"
            ]
        )

    with filter3:

        sorting = st.selectbox(
            "Sort",
            [
                "Newest",
                "Price: Low to High",
                "Price: High to Low",
                "Name: A-Z"
            ]
        )

    # -------------------------------------------------
    # SORT
    # -------------------------------------------------

    if sorting == "Price: Low to High":

        sort_by = "price"
        sort_order = "asc"

    elif sorting == "Price: High to Low":

        sort_by = "price"
        sort_order = "desc"

    elif sorting == "Name: A-Z":

        sort_by = "name"
        sort_order = "asc"

    else:

        sort_by = "id"
        sort_order = "desc"

    rating_value = None

    if rating != "Any":

        rating_value = float(
            rating.replace("+", "")
        )

    # -------------------------------------------------
    # PRODUCTS
    # -------------------------------------------------

    product_data = get_products(
        search=search if search else None,
        category_id=category_options[
            selected_category
        ],
        min_rating=rating_value,
        sort_by=sort_by,
        sort_order=sort_order,
        page=st.session_state.product_page,
        limit=8
    )

    if not product_data:

        st.error(
            "Unable to load products."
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

    st.caption(
        f"{total} products available"
    )

    # -------------------------------------------------
    # PRODUCT GRID
    # -------------------------------------------------

    for start in range(
        0,
        len(products),
        4
    ):

        row = products[
            start:start + 4
        ]

        cols = st.columns(4)

        for col, product in zip(
            cols,
            row
        ):

            with col:

                with st.container(
                    border=True
                ):

                    st.markdown(
                        f"# {product_icon(product['name'])}"
                    )

                    st.subheader(
                        product["name"]
                    )

                    description = (
                        product.get("description")
                        or "Product information available."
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

                    if st.button(
                        "🛒 Add to Cart",
                        key=f"add_{product['id']}",
                        type="primary",
                        use_container_width=True
                    ):

                        st.info(
                            "Cart integration coming next."
                        )

    # -------------------------------------------------
    # PAGINATION
    # -------------------------------------------------

    if pages > 1:

        st.divider()

        prev, page, nxt = st.columns(
            [1, 2, 1]
        )

        with prev:

            if st.button(
                "← Previous",
                disabled=(
                    st.session_state.product_page <= 1
                ),
                use_container_width=True
            ):

                st.session_state.product_page -= 1
                st.rerun()

        with page:

            st.write(
                f"Page "
                f"{st.session_state.product_page}"
                f" / {pages}"
            )

        with nxt:

            if st.button(
                "Next →",
                disabled=(
                    st.session_state.product_page >= pages
                ),
                use_container_width=True
            ):

                st.session_state.product_page += 1
                st.rerun()

    # -------------------------------------------------
    # BENEFITS
    # -------------------------------------------------

    st.divider()

    b1, b2, b3, b4 = st.columns(4)

    with b1:

        st.info(
            "🚚 **Free Delivery**\n\n"
            "Fast and convenient delivery."
        )

    with b2:

        st.info(
            "🔒 **Secure Payments**\n\n"
            "Safe checkout experience."
        )

    with b3:

        st.info(
            "↩️ **Easy Returns**\n\n"
            "Simple return experience."
        )

    with b4:

        st.info(
            "🤖 **AI Support**\n\n"
            "Get help anytime."
        )


# =====================================================
# MAIN APP
# =====================================================

def main_app():

    user = st.session_state.user

    # -------------------------------------------------
    # SIDEBAR
    # -------------------------------------------------

    with st.sidebar:

        st.title("🛍️ ShopPilot-AI")

        st.divider()

        st.subheader("👤 Account")

        st.write(
            f"**{user.get('name', '-')}"
        )

        st.caption(
            user.get("email", "-")
        )

        st.caption(
            f"Role: {user.get('role', '-')}"
        )

        st.divider()

        st.write("### AI Features")

        st.write("🔎 Smart Search")
        st.write("🧠 RAG Recommendations")
        st.write("🛒 Cart Assistant")
        st.write("🎟️ Coupon Assistant")
        st.write("💳 AI Checkout")

        st.divider()

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            logout()

    # -------------------------------------------------
    # SHOP
    # -------------------------------------------------

    shop_page()

    # -------------------------------------------------
    # FLOATING AI
    # -------------------------------------------------

    floating_ai()


# =====================================================
# ENTRY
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