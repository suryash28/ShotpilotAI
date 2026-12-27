
from datetime import datetime, timezone
import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.core.security import (
    get_current_user,
    get_optional_current_user
)
from backend.app.models.ai_conversation import AIConversation
from backend.app.models.user import User
from backend.app.models.product import Product
from backend.app.ai.agent.graph import run_agent
from backend.app.ai.rag.recommendations import recommend_products
from backend.app.ai.rag.retriever import (
    detect_category,
    extract_budget,
    get_requested_appliance,
    APPLIANCE_GROUPS,
)


router = APIRouter(
    prefix="/ai",
    tags=["AI Assistant"]
)


# --------------------------------------------------
# REQUEST SCHEMAS
# --------------------------------------------------

class CreateConversationRequest(BaseModel):
    title: str = Field(
        default="New Conversation",
        max_length=200
    )


class ChatRequest(BaseModel):
    # None means a temporary guest chat or a new chat.
    conversation_id: int | None = None

    message: str = Field(
        min_length=1,
        max_length=4000
    )


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_user_conversation(
    conversation_id: int,
    user_id: int,
    db: Session
):
    """Fetch a conversation belonging to the logged-in user."""

    conversation = (
        db.query(AIConversation)
        .filter(
            AIConversation.id == conversation_id,
            AIConversation.user_id == user_id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return conversation


def extract_text_history(agent_state: dict) -> list:
    """Store only serializable user and assistant text messages."""

    history = []

    for message in agent_state.get("messages", []):
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")

        if (
            role in ("user", "assistant")
            and isinstance(content, str)
        ):
            history.append({
                "role": role,
                "content": content
            })

    return history


def extract_product_ids(agent_state: dict) -> list[int]:
    """Extract product IDs from product-related tool results."""

    product_ids = []
    seen_ids = set()

    def add_product_id(value):
        if isinstance(value, bool):
            return

        try:
            product_id = int(value)
        except (TypeError, ValueError):
            return

        if product_id > 0 and product_id not in seen_ids:
            seen_ids.add(product_id)
            product_ids.append(product_id)

    def extract_from_items(items, id_key="product_id"):
        if not isinstance(items, list):
            return

        for item in items:
            if not isinstance(item, dict):
                continue

            product_id = item.get(id_key)

            if product_id is None and id_key == "product_id":
                product_id = item.get("id")

            add_product_id(product_id)

    for tool_entry in agent_state.get("tool_results", []):
        if not isinstance(tool_entry, dict):
            continue

        tool_name = tool_entry.get("tool")
        tool_result = tool_entry.get("result")

        if tool_name == "product_search":
            extract_from_items(
                tool_result,
                id_key="id"
            )

        elif tool_name == "recommend_products":
            if (
                isinstance(tool_result, dict)
                and tool_result.get("success")
            ):
                extract_from_items(
                    tool_result.get("recommendations", [])
                )

        elif tool_name == "semantic_product_search":
            if isinstance(tool_result, list):
                extract_from_items(tool_result)

            elif isinstance(tool_result, dict):
                extract_from_items(
                    tool_result.get("results", [])
                )

        elif tool_name == "get_product_details":
            if isinstance(tool_result, dict):
                if not tool_result.get("error"):
                    add_product_id(tool_result.get("id"))

    return product_ids


def build_product_cards(
    agent_state: dict,
    db: Session
) -> list[dict]:
    """
    Build product cards using actual database records.
    Prices and images are never taken from AI-generated text.
    """

    product_ids = extract_product_ids(agent_state)

    if not product_ids:
        return []

    products = (
        db.query(Product)
        .filter(Product.id.in_(product_ids))
        .all()
    )

    products_by_id = {
        product.id: product
        for product in products
    }

    product_cards = []

    # Preserve the order returned by AI tools.
    for product_id in product_ids:
        product = products_by_id.get(product_id)

        if not product:
            continue

        category_name = None

        if product.category:
            category_name = getattr(
                product.category,
                "name",
                None
            )

        product_cards.append({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": float(product.price),
            "image_url": product.image_url,
            "category_id": product.category_id,
            "category": category_name
        })

    return product_cards


def build_catalog_match_cards(
    query: str,
    category_name: str,
    db: Session,
) -> list[dict]:
    """Match direct product requests against the live database catalog.

    The FAISS recommendation index can contain stale product IDs after a
    production database is seeded or changed. Direct category requests must
    therefore resolve and filter products using the database records that
    power the storefront.
    """
    products = (
        db.query(Product)
        .filter(Product.category.has(name=category_name))
        .order_by(Product.price.asc(), Product.id.asc())
        .all()
    )

    max_budget = extract_budget(query)
    normalized_query = query.lower()
    gaming_laptop = (
        category_name == "Laptops"
        and "gaming" in normalized_query
    )
    gaming_terms = ("gaming", "rtx", "gtx", "geforce", "radeon rx", "arc graphics")
    requested_appliance = get_requested_appliance(query)
    cards = []
    for product in products:
        if max_budget is not None and float(product.price) > max_budget:
            continue

        product_text = f"{product.name} {product.description or ''}".lower()
        if requested_appliance:
            aliases = APPLIANCE_GROUPS[requested_appliance]
            if not any(alias in product_text for alias in aliases):
                continue
        if gaming_laptop and not any(term in product_text for term in gaming_terms):
            continue

        cards.append({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": float(product.price),
            "image_url": product.image_url,
            "category_id": product.category_id,
            "category": product.category.name if product.category else category_name,
        })
        if len(cards) == 6:
            break

    return cards


def conversation_to_dict(conversation: AIConversation) -> dict:
    """Convert conversation model into API response data."""

    return {
        "id": conversation.id,
        "title": conversation.title,
        "messages": conversation.messages or [],
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at
    }


# --------------------------------------------------
# CREATE NEW CONVERSATION
# LOGIN REQUIRED
# --------------------------------------------------

@router.post("/conversations")
def create_conversation(
    request: CreateConversationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = AIConversation(
        user_id=current_user.id,
        title=request.title.strip() or "New Conversation",
        messages=[]
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "success": True,
        "conversation": conversation_to_dict(conversation)
    }


# --------------------------------------------------
# GET ALL USER CONVERSATIONS
# LOGIN REQUIRED
# --------------------------------------------------

@router.get("/conversations")
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversations = (
        db.query(AIConversation)
        .filter(
            AIConversation.user_id == current_user.id
        )
        .order_by(
            AIConversation.updated_at.desc()
        )
        .all()
    )

    return {
        "success": True,
        "conversations": [
            conversation_to_dict(item)
            for item in conversations
        ]
    }


# --------------------------------------------------
# GET SINGLE CONVERSATION
# LOGIN REQUIRED
# --------------------------------------------------

@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = get_user_conversation(
        conversation_id,
        current_user.id,
        db
    )

    return {
        "success": True,
        "conversation": conversation_to_dict(conversation)
    }


# --------------------------------------------------
# CHAT WITH AI AGENT
# GUEST + AUTHENTICATED USER
# --------------------------------------------------

@router.post("/chat")
def chat_with_agent(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user)
):
    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    # ----------------------------------------------
    # GUEST MODE
    # ----------------------------------------------

    if current_user is None:

        # Guests cannot access an existing conversation.
        if request.conversation_id is not None:
            raise HTTPException(
                status_code=401,
                detail="Please login to access saved conversations."
            )

        previous_state = {
            "messages": [],
            "coupon_code": None
        }

        conversation = None

        authenticated_user_id = None

    # ----------------------------------------------
    # AUTHENTICATED MODE
    # ----------------------------------------------

    else:

        authenticated_user_id = str(current_user.id)

        if request.conversation_id is not None:

            conversation = get_user_conversation(
                request.conversation_id,
                current_user.id,
                db
            )

        else:
            # Create a conversation automatically if needed.
            conversation = AIConversation(
                user_id=current_user.id,
                title="New Conversation",
                messages=[]
            )

            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        previous_state = {
            "messages": conversation.messages or [],
            "coupon_code": None
        }

    # ----------------------------------------------
    # RUN AI AGENT
    # ----------------------------------------------

    is_first_message = (
        conversation is not None
        and not conversation.messages
    )

    try:

        transaction_intent = re.search(
            r"\b(add|remove|update|cart|checkout|coupon|buy|purchase|order|pay)\b",
            user_message,
            re.IGNORECASE,
        )
        catalog_lookup_intent = (
            detect_category(user_message) is not None
            and transaction_intent is None
        )

        if catalog_lookup_intent:
            # A direct product request is answered from the filtered catalog,
            # without asking the language model to choose a tool or category.
            recommendation_result = recommend_products(
                user_message,
                top_k=6,
            )
            assistant_response = "Matching catalog products are being verified."
            agent_state = {
                "messages": [
                    *(previous_state.get("messages", []) or []),
                    {"role": "user", "content": user_message},
                    {"role": "assistant", "content": assistant_response},
                ],
                "tool_results": [{
                    "tool": "recommend_products",
                    "result": recommendation_result,
                }],
                "coupon_code": previous_state.get("coupon_code"),
            }
        else:
            result = run_agent(
                user_input=user_message,
                user_id=authenticated_user_id,
                previous_state=previous_state
            )

            if not isinstance(result, dict):
                raise RuntimeError(
                    "Invalid response from AI agent."
                )

            assistant_response = result.get("response", "")

            if not isinstance(assistant_response, str):
                raise RuntimeError(
                    "AI agent returned an invalid response."
                )

            agent_state = result.get("state", {})

            if not isinstance(agent_state, dict):
                raise RuntimeError(
                    "AI agent returned an invalid state."
                )

        # ------------------------------------------
        # EXTRACT CHAT HISTORY
        # ------------------------------------------

        updated_history = extract_text_history(
            agent_state
        )

        # ------------------------------------------
        # BUILD PRODUCT CARDS
        # ------------------------------------------

        if catalog_lookup_intent:
            product_cards = build_catalog_match_cards(
                user_message,
                detect_category(user_message),
                db,
            )
            if product_cards:
                assistant_response = (
                    "Here are matching products from our catalog:\n"
                    + "\n".join(
                        f"- {card['name']} — ₹{card['price']:,.0f}"
                        for card in product_cards
                    )
                )
            else:
                assistant_response = (
                    "I couldn't find products in the catalog that match that request. "
                    "Try another product type or add a budget."
                )
        else:
            product_cards = build_product_cards(
                agent_state,
                db
            )

        # The chat client renders the saved message list, so keep its final
        # assistant entry in sync with any verified response above.
        if updated_history and updated_history[-1].get("role") == "assistant":
            updated_history[-1]["content"] = assistant_response

        # ------------------------------------------
        # SAVE ONLY AUTHENTICATED CONVERSATIONS
        # ------------------------------------------

        conversation_id = None

        if current_user is not None and conversation is not None:

            conversation.messages = updated_history

            if (
                is_first_message
                and conversation.title == "New Conversation"
            ):
                conversation.title = user_message[:60]

            conversation.updated_at = datetime.now(timezone.utc)

            db.commit()
            db.refresh(conversation)

            conversation_id = conversation.id

        # ------------------------------------------
        # API RESPONSE
        # ------------------------------------------

        return {
            "success": True,
            "conversation_id": conversation_id,
            "response": assistant_response,
            "product_cards": product_cards,
            "coupon_code": agent_state.get("coupon_code"),
            "messages": updated_history
        }

    except HTTPException:
        raise

    except Exception as error:

        db.rollback()

        # Do not expose internal errors to the frontend.
        print(
            f"[AI CHAT ERROR] {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI assistant could not process your "
                "message. Please try again."
            )
        )

