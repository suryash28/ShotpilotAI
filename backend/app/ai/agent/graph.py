import json
import re
from typing import TypedDict
from dotenv import load_dotenv
from groq import Groq
from langgraph.graph import StateGraph, START, END
from backend.app.ai.rag.recommendations import recommend_products
from backend.app.ai.rag.retriever import semantic_search
from backend.app.ai.tools.product_tools import (
    search_products,
    check_inventory,
    get_product_details,
    add_to_cart,
    get_cart_details,
    remove_from_cart,
    update_cart_quantity,
    apply_coupon_tool,
)
load_dotenv()
# =========================================================
# 1. Agent State
# =========================================================
class AgentState(TypedDict):
    messages: list
    user_id: str | None
    cart_id: int | None
    coupon_code: str | None
    last_tool: str | None
    tool_results: list
# =========================================================
# 2. Groq Client
# =========================================================
client = Groq()
MODEL = "openai/gpt-oss-20b"
# =========================================================
# 3. Tool Definitions
# =========================================================
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "product_search",
            "description": (
                "Search products from the ShopPilot-AI database. "
                "Use this tool when the user wants to find products "
                "based on keyword, category, or price range."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "search": {
                        "type": ["string", "null"]
                    },
                    "category_id": {
                        "type": ["integer", "null"]
                    },
                    "min_price": {
                        "type": ["number", "null"]
                    },
                    "max_price": {
                        "type": ["number", "null"]
                    },
                },
                "required": [
                    "search",
                    "category_id",
                    "min_price",
                    "max_price",
                ],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": (
                "Check current stock availability of a product variant."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_variant_id": {
                        "type": "integer"
                    }
                },
                "required": ["product_variant_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_product_details",
            "description": (
                "Get detailed information about a specific product."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "integer"
                    }
                },
                "required": ["product_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_to_cart",
            "description": (
                "Add a product variant to the authenticated customer's "
                "cart when explicitly requested."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string"
                    },
                    "product_variant_id": {
                        "type": "integer"
                    },
                    "quantity": {
                        "type": "integer"
                    }
                },
                "required": [
                    "customer_id",
                    "product_variant_id",
                    "quantity"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_cart_details",
            "description": (
                "Get the authenticated customer's active shopping cart."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string"
                    }
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remove_from_cart",
            "description": (
                "Remove an item from the authenticated customer's cart "
                "when explicitly requested."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string"
                    },
                    "cart_item_id": {
                        "type": "integer"
                    }
                },
                "required": [
                    "customer_id",
                    "cart_item_id"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_cart_quantity",
            "description": (
                "Update the quantity of an item in the authenticated "
                "customer's cart."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string"
                    },
                    "cart_item_id": {
                        "type": "integer"
                    },
                    "quantity": {
                        "type": "integer"
                    }
                },
                "required": [
                    "customer_id",
                    "cart_item_id",
                    "quantity"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "apply_coupon",
            "description": (
                "Validate a coupon and calculate the discount "
                "for the authenticated customer's active cart."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string"
                    },
                    "coupon_code": {
                        "type": "string"
                    }
                },
                "required": [
                    "customer_id",
                    "coupon_code"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "semantic_product_search",
            "description": (
                "Search products using semantic similarity. "
                "Use natural-language product requirements."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string"
                    },
                    "top_k": {
                        "type": "integer"
                    }
                },
                "required": ["query", "top_k"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_products",
            "description": (
                "Recommend products based on natural-language "
                "customer requirements."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_requirement": {
                        "type": "string"
                    },
                    "top_k": {
                        "type": "integer"
                    }
                },
                "required": [
                    "user_requirement",
                    "top_k"
                ]
            }
        }
    },
]
# =========================================================
# 4. Execute Tools
# =========================================================
def execute_tool(
    tool_name: str,
    arguments: dict,
    state: dict | None = None
):
    state = state or {}
    # These operations require an authenticated customer.
    protected_tools = {
        "add_to_cart",
        "get_cart_details",
        "remove_from_cart",
        "update_cart_quantity",
        "apply_coupon",
        "checkout_cart",
    }
    user_id = state.get("user_id")
    # Enforce authentication in the backend, not only in the frontend.
    if tool_name in protected_tools and not user_id:
        return {
            "success": False,
            "error": "LOGIN_REQUIRED",
            "message": (
                "Please login to use cart, coupon and checkout features."
            ),
        }
    # Never trust customer_id supplied by the LLM.
    customer_id = str(user_id) if user_id is not None else None
    if tool_name == "product_search":
        return search_products(
            search=arguments.get("search"),
            category_id=arguments.get("category_id"),
            min_price=arguments.get("min_price"),
            max_price=arguments.get("max_price"),
        )
    if tool_name == "check_inventory":
        return check_inventory(
            product_variant_id=arguments.get(
                "product_variant_id"
            )
        )
    if tool_name == "get_product_details":
        return get_product_details(
            product_id=arguments.get("product_id")
        )
    if tool_name == "add_to_cart":
        return add_to_cart(
            customer_id=customer_id,
            product_variant_id=arguments.get(
                "product_variant_id"
            ),
            quantity=arguments.get("quantity")
        )
    if tool_name == "get_cart_details":
        return get_cart_details(
            customer_id=customer_id
        )
    if tool_name == "remove_from_cart":
        return remove_from_cart(
            customer_id=customer_id,
            cart_item_id=arguments.get("cart_item_id")
        )
    if tool_name == "update_cart_quantity":
        return update_cart_quantity(
            customer_id=customer_id,
            cart_item_id=arguments.get("cart_item_id"),
            quantity=arguments.get("quantity")
        )
    if tool_name == "apply_coupon":
        return apply_coupon_tool(
            customer_id=customer_id,
            coupon_code=arguments.get("coupon_code")
        )
    if tool_name == "checkout_cart":
        return {
            "success": False,
            "message": (
                "AI checkout is currently unavailable. "
                "Please complete your order through the regular "
                "checkout page."
            )
        }
    if tool_name == "semantic_product_search":
        return semantic_search(
            query=arguments.get("query"),
            top_k=arguments.get("top_k", 3)
        )
    if tool_name == "recommend_products":
        return recommend_products(
            user_requirement=arguments.get(
                "user_requirement"
            ),
            top_k=arguments.get("top_k", 3)
        )
    return {
        "error": f"Unknown tool: {tool_name}"
    }
# =========================================================
# 5. Response Sanitization
# =========================================================
def sanitize_product_response(response: str) -> str:
    if not response:
        return ""
    patterns = [
        r"[^.!?]\*\bshould give you\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bdecent performance\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bsolid\b[^.!?]\*\bworkloads?\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bideal\b[^.!?]\*\bworkloads?\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bperfect\b[^.!?]\*\bworkloads?\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bbest\b[^.!?]\*\bworkloads?\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bpowerful\b[^.!?]\*\bworkloads?\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bsuitable for\b[^.!?]\*\bworkloads?\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bperformance\b[^.!?]\*\bmachine[- ]learning\b[^.!?]\*[.!?]",
        r"[^.!?]\*\bmachine[- ]learning workloads?\b[^.!?]\*[.!?]",
    ]
    for pattern in patterns:
        response = re.sub(
            pattern,
            "",
            response,
            flags=re.IGNORECASE
        )
    response = re.sub(
        r"Here are five laptops",
        "Here are the available laptops",
        response,
        flags=re.IGNORECASE
    )
    response = re.sub(
        r"\*\*\n\*\*\s\*\*\*\n\*\*\s\*\*\*\n\*{2,}",
        "\n\n",
        response
    )
    return response.strip()
# =========================================================
# 6. Recommendation Formatting
# =========================================================
def format_recommendation_response(tool_result: dict) -> str:
    if not isinstance(tool_result, dict):
        return "No relevant products found."
    if not tool_result.get("success"):
        return tool_result.get(
            "message",
            "No relevant products found."
        )
    recommendations = tool_result.get(
        "recommendations",
        []
    )
    if not recommendations:
        return "No relevant products found."
    lines = [
        "Here are the available products matching your requirement:\n",
        "| # | Product ID | Product | Description | Base Price |",
        "|---|---|---|---|---|"
    ]
    for index, recommendation in enumerate(
        recommendations,
        start=1
    ):
        product_id = recommendation.get(
            "product_id",
            "N/A"
        )
        product_information = recommendation.get(
            "product_information",
            ""
        )
        name_match = re.search(
            r"Product Name:\s*(.+)",
            product_information
        )
        description_match = re.search(
            r"Description:\s*(.+)",
            product_information
        )
        price_match = re.search(
            r"Base Price:\s*₹?([\d.]+)",
            product_information
        )
        name = (
            name_match.group(1).strip()
            if name_match else "Unavailable"
        )
        description = (
            description_match.group(1).strip()
            if description_match else "Unavailable"
        )
        price = (
            price_match.group(1).strip()
            if price_match else None
        )
        if price:
            try:
                price = f"₹{float(price):,.0f}"
            except ValueError:
                price = f"₹{price}"
        else:
            price = "Unavailable"
        lines.append(
            f"| {index} | {product_id} | "
            f"{name} | {description} | {price} |"
        )
    lines.append(
        "\nProduct information shown above is based "
        "on the ShopPilot-AI catalog."
    )
    return "\n".join(lines)
# =========================================================
# 7. Agent Node
# =========================================================

def _money(value):
    return "₹{:,.2f}".format(float(value))


def _tool_error(result):
    if isinstance(result, dict):
        if result.get("success") is False or result.get("error"):
            return str(result.get("message") or result.get("error") or "The operation failed.")
    return None


def _catalog_lines(results):
    lines = []
    for item in results:
        if not isinstance(item, dict):
            continue
        if "product_information" in item or "text" in item:
            raw = item.get("product_information", item.get("text", ""))
            name = re.search(r"(?m)^Product Name:\s*(.+)", raw)
            price = re.search(r"(?m)^Base Price:\s*[\s₹]*([\d,.]+)", raw)
            description = re.search(r"(?ms)^Description:\s*(.*?)(?=^Category:|^Base Price:|\Z)", raw)
            if name and price:
                line = f"- {name.group(1).strip()} — {_money(price.group(1).replace(',', ''))}"
                if description:
                    desc = " ".join(description.group(1).split())
                    if desc:
                        line += f"\n  {desc}"
                lines.append(line)
        elif item.get("name") and item.get("price") is not None:
            lines.append(f"- {item['name']} — {_money(item['price'])}")
    return lines


def _cart_text(cart):
    if not isinstance(cart, dict):
        return "I could not verify the cart."
    if _tool_error(cart):
        return "Cart could not be verified: " + _tool_error(cart)
    items = cart.get("items", [])
    if not items:
        return "Your cart is empty."
    lines = ["Your current cart:"]
    for item in items:
        lines.append(
            f"- {item.get('product_name')} ({item.get('variant_name')}), "
            f"quantity {item.get('quantity')} — {_money(item.get('total_price', 0))}"
        )
    lines.append(f"Total: {_money(cart.get('cart_total', 0))}")
    return "\n".join(lines)


def grounded_tool_response(tool_results, state):
    """Render only verified tool outputs; never use the model's transaction claims."""
    sections = []
    last_mutation = None
    cart_after = None
    catalog_search_tools = {"product_search", "semantic_product_search", "recommend_products"}

    def catalog_items(result):
        if isinstance(result, list):
            return result
        if isinstance(result, dict):
            return result.get("recommendations", result.get("results", []))
        return []

    has_verified_catalog_matches = any(
        entry.get("tool") in catalog_search_tools
        and not _tool_error(entry.get("result"))
        and bool(_catalog_lines(catalog_items(entry.get("result"))))
        for entry in tool_results
    )
    for entry in tool_results:
        name, result = entry["tool"], entry["result"]
        error = _tool_error(result)
        if name in catalog_search_tools:
            items = catalog_items(result)
            if error or not isinstance(items, list) or not items:
                if not has_verified_catalog_matches:
                    sections.append("I couldn't find matching products in the current catalog for those requirements.")
            else:
                lines = _catalog_lines(items)
                if lines:
                    sections.append("Matching catalog products:\n" + "\n".join(lines))
                elif not has_verified_catalog_matches:
                    sections.append("I couldn't verify the product details in the catalog results.")
        elif name == "get_product_details":
            if error or not isinstance(result, dict):
                sections.append("Product details could not be verified: " + (error or "No data."))
            else:
                lines = _catalog_lines([result])
                for variant in result.get("variants", []):
                    lines.append(f"- Variant: {variant.get('variant_name')} (ID {variant.get('variant_id')}) — {_money(variant.get('price', 0))}; available stock: {variant.get('available_stock', 0)}")
                sections.append("\n".join(lines) if lines else "Product details are unavailable.")
        elif name == "check_inventory":
            if error:
                sections.append("Inventory check failed: " + error)
            elif isinstance(result, dict) and "available_stock" in result:
                sections.append(f"Verified available stock: {result['available_stock']} units.")
            else:
                sections.append("Inventory could not be verified.")
        elif name in {"add_to_cart", "remove_from_cart", "update_cart_quantity"}:
            if error:
                sections.append(f"Cart operation failed: {error}")
            elif isinstance(result, dict) and result.get("message") and result.get("cart_id") is not None:
                sections.append(str(result["message"]))
                last_mutation = name
            else:
                sections.append("I couldn't confirm that the cart operation succeeded.")
        elif name == "get_cart_details":
            cart_after = result
            sections.append(_cart_text(result))
        elif name == "apply_coupon":
            if error:
                sections.append("Coupon was not validated: " + error)
            elif isinstance(result, dict) and all(k in result for k in ("coupon_code", "cart_total", "discount_amount", "final_amount")):
                sections.append(f"Coupon {result['coupon_code']} is valid. Cart total: {_money(result['cart_total'])}; discount: {_money(result['discount_amount'])}; final amount: {_money(result['final_amount'])}.")
            else:
                sections.append("I couldn't verify the coupon.")
        elif name == "checkout_cart":
            sections.append("AI checkout is currently unavailable. No order was placed by this chat.")
        else:
            sections.append("I couldn't verify that operation.")
    # A readback is authoritative for cart contents after a committed mutation.
    last_mutation_index = max((i for i, e in enumerate(tool_results) if e["tool"] in {"add_to_cart", "remove_from_cart", "update_cart_quantity"} and not _tool_error(e["result"])), default=-1)
    if last_mutation and not any(e["tool"] == "get_cart_details" for e in tool_results[last_mutation_index + 1:]):
        try:
            cart_after = get_cart_details(customer_id=str(state["user_id"]))
            sections.append(_cart_text(cart_after))
        except Exception:
            sections.append("The change was reported successful, but I couldn't independently verify the updated cart.")
    return "\n\n".join(sections)


def _last_user_text(messages):
    for message in reversed(messages):
        if isinstance(message, dict) and message.get("role") == "user":
            return message.get("content", "")
    return ""


def _catalog_or_transaction_intent(text):
    return bool(re.search(
        r"\b(laptops?|phones?|mobiles?|tablets?|headphones?|earbuds?|smartwatches?|"
        r"televisions?|tvs?|cameras?|speakers?|keyboards?|mouse|mice|products?|"
        r"washing machines?|refrigerators?|gaming|catalog|stock|inventory|"
        r"price|cost|discount|coupon|cart|checkout|order|payment|shipping|"
        r"add|remove|buy|purchase|recommend|available)\b", text, re.I))


def _checkout_request(text):
    text = text.strip().lower()
    if re.match(r"^(how|what|why|when|where|explain|can you explain)\b", text):
        return False
    return bool(re.search(
        r"\b(check\s*out|checkout|place (?:my |the )?order|proceed to payment|complete (?:my |the )?(?:purchase|order))\b",
        text, re.I
    ))


def agent_node(state: AgentState):
    messages = state["messages"]
    user_text = _last_user_text(messages)
    if not state.get("tool_results") and _checkout_request(user_text):
        content = "AI checkout is currently unavailable. No order was placed by this chat."
        if not state.get("user_id"):
            content = "Please log in to use checkout. AI checkout is currently unavailable."
        return {**state, "messages": messages + [{"role": "assistant", "content": content}]}
    if len(state.get("tool_results", [])) >= 12:
        content = grounded_tool_response(state["tool_results"], state)
        return {**state, "messages": messages + [{"role": "assistant", "content": content}]}

    system_message = {
        "role": "system",
        "content": (
            "You are ShopPilot-AI, an e-commerce assistant.\n\n"
            + (
                f"Authenticated customer ID: {state['user_id']}\n\n"
                if state.get("user_id")
                else "User mode: Guest (not authenticated).\n\n"
            )
            + "USER CONTEXT RULES:\n"
            "- For authenticated users, use only their authenticated ID for cart operations.\n"
            "- Never ask the customer for their customer ID.\n"
            "- Never change or invent the customer ID.\n"
            "- Guest users can browse products and receive recommendations.\n"
            "- Guest users must login before cart, coupon or checkout operations.\n\n"
            "PRODUCT RULES:\n"
            "- Use only product information returned by tools.\n"
            "- Never invent product specifications or prices.\n"
            "- Never make unsupported performance claims.\n"
            "- If information is unavailable, say so clearly.\n"
            "- Always use INR (₹) for prices.\n"
            "- Do not combine specifications from different products.\n\n"
            "TRANSACTION RULES:\n"
            "- Only confirm cart changes when the corresponding tool succeeds.\n"
            "- Only confirm coupon validation when the tool succeeds.\n"
            "- AI checkout is currently unavailable.\n"
            "- Direct users to the regular website checkout page.\n"
            "- Never claim that an order has been placed unless a valid "
            "checkout tool explicitly confirms it.\n"
            "- Never claim that payment, email, SMS or shipping "
            "notifications were sent unless a tool confirms it.\n\n"
            "GENERAL RULES:\n"
            "- Be concise, friendly and helpful.\n"
            "- Never fabricate information.\n"
            "- Never invent links, product URLs, discounts or order status.\n"
            "- If a tool returns no results or an error, stop and report it.\n"
            "- For product or account facts, always call the appropriate tool.\n"
        )
    }
    # Add system prompt only for the current model request.
    model_messages = [system_message] + messages
    response = client.chat.completions.create(
        model=MODEL,
        messages=model_messages,
        tools=TOOLS,
        tool_choice="auto",
    )
    assistant_message = response.choices[0].message
    # -----------------------------------------------------
    # Final response
    # -----------------------------------------------------
    if not assistant_message.tool_calls:
        if state.get("tool_results"):
            final_content = grounded_tool_response(state["tool_results"], state)
        elif _catalog_or_transaction_intent(_last_user_text(messages)):
            final_content = (
                "I couldn't verify that from the current catalog or account. "
                "Please specify the product or operation you'd like me to check."
            )
        else:
            text = _last_user_text(messages).strip().lower().rstrip("!. ")
            if text in {"hi", "hello", "hey", "thanks", "thank you", "namaste"}:
                final_content = "Hello! I can help you browse products, compare catalog details, check stock, and manage your cart."
            elif re.fullmatch(r"(what can you do|how can you help(?: me)?|help)", text):
                final_content = "I can search the ShopPilot catalog, check product details and stock, manage your cart, and validate a coupon. What would you like to check?"
            else:
                final_content = "Please tell me which product or cart operation you want me to check. I can only confirm information returned by the ShopPilot tools."
        messages.append({"role": "assistant", "content": final_content})
        return {
            "messages": messages,
            "user_id": state["user_id"],
            "cart_id": state.get("cart_id"),
            "last_tool": state.get("last_tool"),
            "tool_results": state.get("tool_results", []),
            "coupon_code": state.get("coupon_code"),
        }
    # -----------------------------------------------------
    # Tool execution
    # -----------------------------------------------------
    messages.append(assistant_message)
    tool_results = list(state.get("tool_results", []))
    for tool_call in assistant_message.tool_calls:
        tool_name = tool_call.function.name
        try:
            arguments = json.loads(tool_call.function.arguments)
            if not isinstance(arguments, dict):
                arguments = {}
        except (TypeError, ValueError):
            arguments = {}
        # Do not log arguments because they may contain user IDs.
        print(f"\n[AGENT TOOL CALL] {tool_name}")
        try:
            tool_result = execute_tool(tool_name, arguments, state)
        except Exception:
            tool_result = {"success": False, "error": "TOOL_UNAVAILABLE", "message": "The requested tool could not be completed. Please try again."}
        if (
            tool_name == "apply_coupon"
            and isinstance(tool_result, dict)
            and not _tool_error(tool_result)
            and tool_result.get("coupon_code")
        ):
            state["coupon_code"] = tool_result["coupon_code"]
        tool_results.append({
            "tool": tool_name,
            "arguments": arguments,
            "result": tool_result
        })
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "name": tool_name,
            "content": json.dumps(
                tool_result,
                default=str
            )
        })
    return {
        "messages": messages,
        "user_id": state["user_id"],
        "cart_id": state.get("cart_id"),
        "last_tool": assistant_message.tool_calls[-1].function.name,
        "tool_results": tool_results,
        "coupon_code": state.get("coupon_code")
    }
# =========================================================
# 8. Build LangGraph
# =========================================================
graph_builder = StateGraph(AgentState)
graph_builder.add_node(
    "agent",
    agent_node
)
graph_builder.add_edge(
    START,
    "agent"
)
# =========================================================
# 9. Conditional Routing
# =========================================================
def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls"):
        if last_message.tool_calls:
            return "agent"
    if isinstance(last_message, dict):
        if last_message.get("role") == "tool":
            return "agent"
    return END
graph_builder.add_conditional_edges(
    "agent",
    should_continue,
    {
        "agent": "agent",
        END: END
    }
)
# =========================================================
# 10. Compile Graph
# =========================================================
agent = graph_builder.compile()
# =========================================================
# 11. Run Agent
# =========================================================
def run_agent(
    user_input: str,
    user_id: str | None,
    previous_state: dict | None = None
):
    """
    Run ShopPilot-AI agent for an authenticated user.
    Only normalized user/assistant text history is restored.
    """
    # The user ID comes from the authenticated API dependency.
    # None represents a guest session.
    authenticated_user_id = (
        str(user_id) if user_id is not None else None
    )
    if previous_state is None:
        agent_state = {
            "messages": [],
            "user_id": authenticated_user_id,
            "cart_id": None,
            "coupon_code": None,
            "last_tool": None,
            "tool_results": []
        }
    else:
        agent_state = {
            "messages": previous_state.get(
                "messages",
                []
            ).copy(),
            # Never trust user ID from previous state.
            "user_id": authenticated_user_id,
            "cart_id": None,
            "coupon_code": previous_state.get(
                "coupon_code"
            ),
            "last_tool": None,
            "tool_results": []
        }
    # Restore only JSON-compatible user/assistant messages.
    agent_state["messages"] = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in agent_state["messages"]
        if (
            isinstance(message, dict)
            and message.get("role") in ("user", "assistant")
            and isinstance(message.get("content"), str)
        )
    ]
    agent_state["messages"].append({
        "role": "user",
        "content": user_input
    })
    result = agent.invoke(agent_state)
    # Find final assistant response.
    for message in reversed(result["messages"]):
        if (
            isinstance(message, dict)
            and message.get("role") == "assistant"
        ):
            return {
                "response": message.get("content", ""),
                "state": result
            }
    return {
        "response": "Sorry, I could not generate a response.",
        "state": result
    }
