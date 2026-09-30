import json
from typing import TypedDict
import re
from dotenv import load_dotenv
from groq import Groq
from langgraph.graph import StateGraph, START, END
from backend.app.ai.rag.recommendations import recommend_products
from backend.app.ai.tools.product_tools import (
    search_products,
    check_inventory,
    get_product_details,
    add_to_cart,
    get_cart_details,
    remove_from_cart,
    update_cart_quantity,
    apply_coupon_tool,
    checkout_cart,
)
from backend.app.ai.rag.retriever import semantic_search

load_dotenv()


# =========================================================
# 1. Agent State
# =========================================================

class AgentState(TypedDict):
    messages: list
    user_id: str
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

    # -----------------------------------------------------
    # Tool 1: Product Search
    # -----------------------------------------------------

    {
        "type": "function",
        "function": {
            "name": "product_search",
            "description": (
                "Search products from the ShopPilot-AI database. "
                "Use this tool when the user wants to find or "
                "recommend products based on keyword, category, "
                "or price range."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "search": {
                        "type": ["string", "null"],
                        "description": (
                            "Keyword to search in product name "
                            "or description."
                        ),
                    },
                    "category_id": {
                        "type": ["integer", "null"],
                        "description": "Product category ID.",
                    },
                    "min_price": {
                        "type": ["number", "null"],
                        "description": "Minimum product price.",
                    },
                    "max_price": {
                        "type": ["number", "null"],
                        "description": "Maximum product price.",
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


    # -----------------------------------------------------
    # Tool 2: Check Inventory
    # -----------------------------------------------------

    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": (
                "Check the current stock availability of a "
                "product variant. Use this tool when the user "
                "asks whether a product is available or how "
                "many units are in stock."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_variant_id": {
                        "type": "integer",
                        "description": "Product variant ID.",
                    }
                },
                "required": [
                    "product_variant_id"
                ],
            },
        },
    },


    # -----------------------------------------------------
    # Tool 3: Product Details
    # -----------------------------------------------------

    {
        "type": "function",
        "function": {
            "name": "get_product_details",
            "description": (
                "Get detailed information about a product. "
                "Use this tool when the user asks for details, "
                "description, or price of a specific product."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "integer",
                        "description": "Product ID.",
                    }
                },
                "required": [
                    "product_id"
                ],
            },
        },
    },
    {
    "type": "function",
    "function": {
        "name": "add_to_cart",
        "description": (
            "Add a product variant to the customer's active cart. "
            "Use this tool when the user explicitly asks to add "
            "a product to their cart."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID."
                },
                "product_variant_id": {
                    "type": "integer",
                    "description": "Product variant ID."
                },
                "quantity": {
                    "type": "integer",
                    "description": "Number of units to add."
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
            "Get the active shopping cart of a customer. "
            "Use this tool when the user asks to see, view, "
            "or check their cart."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID."
                }
            },
            "required": [
                "customer_id"
            ]
        }
    }
},
    {
    "type": "function",
    "function": {
        "name": "remove_from_cart",
        "description": (
            "Remove a specific cart item from the customer's "
            "active cart. Use this tool only when the user "
            "explicitly asks to remove an item from the cart."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID."
                },
                "cart_item_id": {
                    "type": "integer",
                    "description": "Cart item ID to remove."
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
            "Update the quantity of a specific item in the "
            "customer's active cart. Use this tool when the "
            "user explicitly asks to change, increase, or "
            "decrease the quantity of a cart item."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID."
                },
                "cart_item_id": {
                    "type": "integer",
                    "description": "Cart item ID."
                },
                "quantity": {
                    "type": "integer",
                    "description": "New desired quantity."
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
                "Apply a coupon code to the customer's active cart "
                "and calculate the discount and final payable amount. "
                "Use this tool when the user explicitly asks to "
                "apply or validate a coupon."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer ID."
                    },
                    "coupon_code": {
                        "type": "string",
                        "description": "Coupon code to apply."
                    }
                },
                "required": ["customer_id", "coupon_code"],
            },
        },
    },
    {
    "type": "function",
    "function": {
        "name": "checkout_cart",
        "description": (
            "Complete checkout and create an order for the customer's "
            "active cart. This is a state-changing action. "
            "ONLY use this tool when the user explicitly confirms "
            "the checkout, for example by saying 'confirm checkout', "
            "'yes, place the order', or 'proceed with checkout'."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID."
                },
                "coupon_code": {
                    "type": ["string", "null"],
                    "description": "Coupon code if one should be applied."
                }
            },
            "required": ["customer_id", "coupon_code"],
        },
    },
},  {
    "type": "function",
    "function": {
        "name": "semantic_product_search",
        "description": (
            "Search the ShopPilot-AI product knowledge base using "
            "semantic similarity. Use this tool when the user "
            "describes what they need in natural language, such as "
            "a laptop for programming, a device for machine learning, "
            "or a product matching specific requirements."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "Natural-language description of the "
                        "product the customer is looking for."
                    )
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of relevant products to retrieve."
                }
            },
            "required": ["query", "top_k"],
        },
    },
},
    {
    "type": "function",
    "function": {
        "name": "recommend_products",
        "description": (
            "Recommend products based on the customer's natural-language "
            "requirements using semantic product retrieval. Use this when "
            "the customer asks for recommendations or describes what kind "
            "of product they need."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "user_requirement": {
                    "type": "string",
                    "description": "Natural-language product requirements."
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of products to recommend."
                }
            },
            "required": ["user_requirement", "top_k"],
        },
    },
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

    customer_id = arguments.get(
        "customer_id",
        state.get("user_id")
    )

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
            product_id=arguments.get(
                "product_id"
            )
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
            cart_item_id=arguments.get(
                "cart_item_id"
            )
        )

    if tool_name == "update_cart_quantity":

        return update_cart_quantity(
            customer_id=customer_id,
            cart_item_id=arguments.get(
                "cart_item_id"
            ),
            quantity=arguments.get("quantity")
        )

    if tool_name == "apply_coupon":

        coupon_code = arguments.get(
            "coupon_code"
        )

        return apply_coupon_tool(
            customer_id=customer_id,
            coupon_code=coupon_code
        )

    if tool_name == "checkout_cart":

        # -------------------------------------------------
        # HARD CHECKOUT CONFIRMATION GUARDRAIL
        # -------------------------------------------------

        messages = state.get("messages", [])

        latest_user_message = ""

        for message in reversed(messages):

            if isinstance(message, dict):
                role = message.get("role")
                content = message.get("content", "")

            else:
                role = getattr(message, "role", None)
                content = getattr(message, "content", "")

            if role == "user":
                latest_user_message = (
                    content or ""
                ).strip().lower()
                break

        confirmation_phrases = [
            "confirm checkout",
            "confirm the checkout",
            "confirm order",
            "confirm the order",
            "yes, place the order",
            "yes place the order",
            "place the order",
            "proceed with checkout",
            "proceed to checkout",
            "yes, checkout",
            "yes checkout",
            "i confirm",
            "confirmed"
        ]

        explicit_confirmation = any(
            phrase in latest_user_message
            for phrase in confirmation_phrases
        )

        if not explicit_confirmation:
            return {
                "success": False,
                "checkout_blocked": True,
                "message": (
                    "Checkout requires explicit confirmation. "
                    "Please confirm that you want to place the order."
                )
            }

        # -------------------------------------------------
        # CHECKOUT
        # -------------------------------------------------

        coupon_code = arguments.get("coupon_code")

        if not coupon_code:
            coupon_code = state.get("coupon_code")

        return checkout_cart(
            customer_id=customer_id,
            coupon_code=coupon_code
        )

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
#----------------------------------------------------------


def sanitize_product_response(response: str) -> str:
    """
    Remove unsupported performance/suitability claims from
    general LLM responses.

    Recommendation responses are handled separately by
    format_recommendation_response(), which uses only the
    recommendation tool output.
    """

    if not response:
        return ""

    cleaned_response = response

    patterns = [
        r"[^.!?]*\bshould give you\b[^.!?]*[.!?]",
        r"[^.!?]*\bdecent performance\b[^.!?]*[.!?]",
        r"[^.!?]*\bsolid\b[^.!?]*\bworkloads?\b[^.!?]*[.!?]",
        r"[^.!?]*\bideal\b[^.!?]*\bworkloads?\b[^.!?]*[.!?]",
        r"[^.!?]*\bperfect\b[^.!?]*\bworkloads?\b[^.!?]*[.!?]",
        r"[^.!?]*\bbest\b[^.!?]*\bworkloads?\b[^.!?]*[.!?]",
        r"[^.!?]*\bpowerful\b[^.!?]*\bworkloads?\b[^.!?]*[.!?]",
        r"[^.!?]*\bsuitable for\b[^.!?]*\bworkloads?\b[^.!?]*[.!?]",
        r"[^.!?]*\bperformance\b[^.!?]*\bmachine[- ]learning\b[^.!?]*[.!?]",
        r"[^.!?]*\bmachine[- ]learning workloads?\b[^.!?]*[.!?]",
    ]

    for pattern in patterns:
        cleaned_response = re.sub(
            pattern,
            "",
            cleaned_response,
            flags=re.IGNORECASE
        )

    cleaned_response = re.sub(
        r"Here are five laptops",
        "Here are the available laptops",
        cleaned_response,
        flags=re.IGNORECASE
    )

    cleaned_response = re.sub(
        r"\n\s*\n\s*\n+",
        "\n\n",
        cleaned_response
    )

    return cleaned_response.strip()


def format_recommendation_response(tool_result: dict) -> str:
    """
    Build a recommendation response directly from the
    recommendation tool output.

    This prevents the LLM from adding unsupported product
    claims after RAG retrieval.
    """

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
        "|---|------------|---------|-------------|------------|"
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
            if name_match
            else "Unavailable"
        )

        description = (
            description_match.group(1).strip()
            if description_match
            else "Unavailable"
        )

        price = (
            price_match.group(1).strip()
            if price_match
            else None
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
# 5. Agent Node
# =========================================================

def agent_node(state: AgentState):
    messages = state["messages"]

    system_message = {
    "role": "system",
    "content": (
        "You are ShopPilot-AI, an e-commerce assistant.\n\n"

        f"Authenticated customer ID: {state['user_id']}\n\n"

        "IMPORTANT USER CONTEXT RULES:\n"
        "- The customer ID above is the authenticated user making the request.\n"
        "- For cart, coupon, and order operations, use this authenticated customer ID automatically.\n"
        "- Do NOT ask the user to provide their customer ID.\n"
        "- Do NOT invent or change the customer ID.\n\n"

        "PRODUCT RESPONSE RULES:\n"
        "- When answering product questions using tool results, use ONLY information returned by the tools.\n"
        "- Do not invent product specifications, features, prices, warranty details, battery life, processor details, GPU details, performance claims, or other product facts.\n"
        "- Do not infer that a product is 'ideal', 'best', 'perfect', 'powerful', 'lightweight for ML', or suitable for a specific workload unless the tool result explicitly supports that statement.\n"
        "- Do not convert a product description into an unsupported technical claim.\n"
        "- If a requested product detail is not present in the tool result, say that the information is not available in the catalog.\n"
        "- Do not make suitability, performance, workload, or capability conclusions from specifications unless the catalog explicitly states them.\n"
        "- If listing specifications, only state the specifications themselves; do not explain what workload they can handle unless the tool result explicitly says so.\n"
        "- Always use INR (₹) for prices.\n"
        "- Do not change, approximate, or recalculate a price unless required by a tool result.\n"
        "- When presenting recommendations, preserve the products and information returned by the recommendation tool.\n\n"
        "- Do not combine attributes, features, use cases, or capabilities from different products into a single claim.\n"
        "- When describing a product, attribute each statement only to the specific product whose tool result contains that information.\n"

        "TRANSACTION RESPONSE RULES:\n"
        "- Only claim that an item was added to the cart if the add_to_cart tool succeeded.\n"
        "- Only claim that a coupon was applied if the apply_coupon tool succeeded.\n"
        "- Only claim that an order was placed if the checkout_cart tool succeeded.\n"
        "- Use the exact order ID, subtotal, discount, coupon code, total amount, and status returned by the checkout tool.\n"
        "- Do not claim that an email, SMS, invoice, payment receipt, shipping notification, or confirmation was sent unless a tool explicitly reports that it was sent.\n"
        "- Do not claim that an order has been shipped, delivered, tracked, returned, or refunded unless a tool explicitly reports that status.\n"
        "- Do not mention services or features that are not implemented in the available tools.\n\n"

        "GENERAL RESPONSE RULES:\n"
        "- Be concise and helpful.\n"
        "- Never fabricate information to make the answer more useful.\n"
        "- If information is unavailable, clearly say so instead of guessing."
    )
}
    if not messages or messages[0].get("role") != "system":
      messages.insert(0, system_message)    



    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )

    assistant_message = response.choices[0].message

    # No tool call → final response
    if not assistant_message.tool_calls:

        final_content = assistant_message.content or ""

        # Recommendation responses are formatted directly from
        # the tool output so the LLM cannot invent product claims.
        if state.get("last_tool") == "recommend_products":

            recommendation_result = None

            for previous_result in reversed(
                state.get("tool_results", [])
            ):
                if (
                    previous_result.get("tool")
                    == "recommend_products"
                ):
                    recommendation_result = (
                        previous_result.get("result", {})
                    )
                    break

            if recommendation_result is not None:
                final_content = format_recommendation_response(
                    recommendation_result
                )

        else:
            final_content = sanitize_product_response(
                final_content
            )

        messages.append({
            "role": "assistant",
            "content": final_content,
        })

        return {
            "messages": messages,
            "last_tool": state.get("last_tool"),
            "tool_results": state.get("tool_results", []),
            "coupon_code": state.get("coupon_code"),
        }

    messages.append(assistant_message)

    tool_results = state.get("tool_results", [])

    for tool_call in assistant_message.tool_calls:

        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        print(
            f"\n[AGENT TOOL CALL] "
            f"{tool_name}({arguments})"
        )

        tool_result = execute_tool(
            tool_name,
            arguments,
            state
        )
        if (
            tool_name == "apply_coupon"
            and isinstance(tool_result, dict)
            and tool_result.get("coupon_code")
        ):
            state["coupon_code"] = tool_result["coupon_code"]

        # Track tool result
        tool_results.append({
            "tool": tool_name,
            "arguments": arguments,
            "result": tool_result,
        })

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "name": tool_name,
            "content": json.dumps(
                tool_result,
                default=str
            ),
        })

    return {
        "messages": messages,
        "last_tool": assistant_message.tool_calls[-1].function.name,
        "tool_results": tool_results,
        "coupon_code": state.get("coupon_code"),
    }

# =========================================================
# 6. Build LangGraph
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
# 7. Conditional Routing
# =========================================================

def should_continue(state: AgentState):

    last_message = state["messages"][-1]


    # -----------------------------------------------------
    # Tool calls detected
    # -----------------------------------------------------

    if hasattr(last_message, "tool_calls"):

        if last_message.tool_calls:
            return "agent"


    # -----------------------------------------------------
    # Tool result received
    # -----------------------------------------------------

    if isinstance(last_message, dict):

        if last_message.get("role") == "tool":
            return "agent"


    # -----------------------------------------------------
    # Final response
    # -----------------------------------------------------

    return END


graph_builder.add_conditional_edges(
    "agent",
    should_continue,
    {
        "agent": "agent",
        END: END,
    }
)


# =========================================================
# 8. Compile Graph
# =========================================================

agent = graph_builder.compile()

def run_agent(user_input: str, user_id: str = "1",previous_state: dict | None = None):
    """
    Run ShopPilot-AI agent for a single user request.
    """

    if previous_state is None:

     agent_state = {
        "messages": [],
        "user_id": str(user_id),
        "cart_id": None,
        "coupon_code": None,
        "last_tool": None,
        "tool_results": []
    }

    else:

         agent_state = previous_state.copy()


    agent_state["messages"] = agent_state.get(
       "messages",
    []
).copy()

    agent_state["messages"].append(
    {
        "role": "user",
        "content": user_input
    }
)

    result = agent.invoke(agent_state)

    # Find the final assistant message
    for message in reversed(result["messages"]):

        if isinstance(message, dict):
            if message.get("role") == "assistant":
                return {
                "response": message.get("content", ""),
                 "state": result
}

    return "Sorry, I could not generate a response."