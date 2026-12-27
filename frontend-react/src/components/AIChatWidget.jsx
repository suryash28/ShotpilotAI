import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bot,
  X,
  Sparkles,
  Send,
  Plus,
  MessageSquare,
  Loader2,
  ShoppingBag,
  ChevronLeft,
  AlertCircle,
  LogIn,
} from "lucide-react";

import { useAIChat } from "../context/AIChatContext";
import { useAuth } from "../context/AuthContext";
import ProductArtwork from "./ProductArtwork";
import {
  addToCart,
  createCart,
  getCartDetails,
  getCarts,
  getProductVariants,
  updateCartItem,
} from "../services/api";

export default function AIChatWidget() {
  const {
    isChatOpen,
    closeChat,
    conversations,
    activeConversationId,
    messages,
    isLoading,
    isSending,
    error,
    loadConversations,
    openConversation,
    sendMessage,
    clearCurrentChat,
  } = useAIChat();

  const [input, setInput] = useState("");
  const [showHistory, setShowHistory] = useState(false);
  const [authVersion, setAuthVersion] = useState(0);
  const [cartActions, setCartActions] = useState({});
  const { user } = useAuth();

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const isLoggedIn = Boolean(localStorage.getItem("access_token"));
  const checkoutCoupon = [...messages]
    .reverse()
    .find((message) => message.role === "assistant" && message.checkout_coupon)
    ?.checkout_coupon;

  const addRecommendedProduct = async (product) => {
    if (!user) {
      setCartActions((previous) => ({
        ...previous,
        [String(product.id)]: {
          loading: false,
          message: "Please sign in to add items to your cart.",
        },
      }));
      return;
    }

    const key = String(product.id);
    setCartActions((previous) => ({
      ...previous,
      [key]: { loading: true, message: "" },
    }));

    try {
      const variantsResponse = await getProductVariants(product.id);
      const variants = Array.isArray(variantsResponse.data)
        ? variantsResponse.data
        : [];
      const variant = variants[0];
      if (!variant) throw new Error("This product has no available variant.");

      const cartsResponse = await getCarts();
      const carts = Array.isArray(cartsResponse.data)
        ? cartsResponse.data
        : [];
      let activeCart = carts.find(
        (cart) => String(cart.status).toLowerCase() === "active"
      );

      if (!activeCart) {
        const created = await createCart(user?.id);
        activeCart = created.data;
      }

      const detailResponse = await getCartDetails(activeCart.id);
      const items = Array.isArray(detailResponse.data?.items)
        ? detailResponse.data.items
        : [];
      const existing = items.find(
        (item) => Number(item.product_variant_id) === Number(variant.id)
      );

      if (existing) {
        await updateCartItem(existing.cart_item_id, existing.quantity + 1);
      } else {
        await addToCart({
          cart_id: activeCart.id,
          product_variant_id: variant.id,
          quantity: 1,
        });
      }

      setCartActions((previous) => ({
        ...previous,
        [key]: { loading: false, message: "Added to cart" },
      }));
    } catch (err) {
      setCartActions((previous) => ({
        ...previous,
        [key]: {
          loading: false,
          message:
            err.response?.data?.detail ||
            err.message ||
            "Could not add this item.",
        },
      }));
    }
  };

  // Refresh auth state when the widget is opened.
  useEffect(() => {
    if (isChatOpen) {
      setAuthVersion((value) => value + 1);
    }
  }, [isChatOpen]);

  // Restore previous conversation for authenticated users.
  useEffect(() => {
    if (!isChatOpen || !isLoggedIn) return;

    let cancelled = false;

    const restoreChat = async () => {
      const conversationList = await loadConversations();

      if (cancelled) return;

      const savedId = localStorage.getItem(
        "active_ai_conversation_id"
      );

      const conversationToRestore =
        conversationList.find(
          (item) => String(item.id) === String(savedId)
        ) || conversationList[0];

      if (conversationToRestore && !cancelled) {
        await openConversation(conversationToRestore.id);
      }
    };

    restoreChat().catch((err) => {
      console.error("Chat restoration error:", err);
    });

    return () => {
      cancelled = true;
    };
  }, [
    isChatOpen,
    isLoggedIn,
    authVersion,
    loadConversations,
    openConversation,
  ]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, isSending]);

  useEffect(() => {
    if (isChatOpen && !showHistory) {
      inputRef.current?.focus();
    }
  }, [isChatOpen, showHistory]);

  if (!isChatOpen) return null;

  const handleSendMessage = async (event) => {
    event.preventDefault();

    const message = input.trim();

    if (!message || isSending) return;

    setInput("");
    await sendMessage(message);
  };

  const handleNewChat = () => {
    clearCurrentChat();
    setShowHistory(false);
    setInput("");
    inputRef.current?.focus();
  };

  const handleOpenHistory = async () => {
    setShowHistory(true);

    if (isLoggedIn) {
      await loadConversations();
    }
  };

  const handleOpenConversation = async (conversationId) => {
    const conversation = await openConversation(conversationId);

    if (conversation) {
      setShowHistory(false);
    }
  };

  const suggestions = [
    {
      icon: ShoppingBag,
      text: "Find me a laptop for programming",
    },
    {
      icon: Sparkles,
      text: "Recommend products under ₹20,000",
    },
    {
      icon: MessageSquare,
      text: "Help me choose the best product",
    },
  ];

  return (
    <div className="fixed bottom-4 right-4 z-[100] flex h-[min(650px,calc(100dvh-2rem))] w-[calc(100%-2rem)] max-w-md flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl sm:bottom-6 sm:right-6">

      {/* HEADER */}
      <div className="flex shrink-0 items-center justify-between bg-blue-600 p-4 text-white">
        <div className="flex items-center gap-3">
          {showHistory ? (
            <button
              onClick={() => setShowHistory(false)}
              className="rounded-lg p-2 transition hover:bg-white/20"
              aria-label="Back to chat"
            >
              <ChevronLeft size={22} />
            </button>
          ) : (
            <div className="rounded-full bg-white/20 p-2">
              <Bot size={23} />
            </div>
          )}

          <div>
            <h3 className="font-bold">
              {showHistory ? "Chat History" : "ShopPilot AI"}
            </h3>

            <p className="text-xs text-blue-100">
              {showHistory
                ? "Your previous conversations"
                : isLoggedIn
                  ? "Your AI Shopping Assistant"
                  : "Guest shopping assistant"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {!showHistory && (
            <>
              <button
                onClick={handleOpenHistory}
                title="Chat History"
                aria-label="Chat History"
                className="flex items-center gap-1 rounded-lg px-2 py-2 text-xs transition hover:bg-white/20"
              >
                <MessageSquare size={18} />
                <span className="hidden sm:inline">
                  History
                </span>
              </button>

              <button
                onClick={handleNewChat}
                title="New Chat"
                aria-label="New Chat"
                className="rounded-lg p-2 transition hover:bg-white/20"
              >
                <Plus size={21} />
              </button>
            </>
          )}

          <button
            onClick={closeChat}
            aria-label="Close AI Assistant"
            className="rounded-lg p-2 transition hover:bg-white/20"
          >
            <X size={21} />
          </button>
        </div>
      </div>

      {/* CHAT HISTORY */}
      {showHistory ? (
        <div className="flex-1 overflow-y-auto p-4">
          {!isLoggedIn ? (
            <div className="flex h-full flex-col items-center justify-center px-4 text-center">
              <div className="mb-4 rounded-full bg-blue-50 p-5 text-blue-600">
                <MessageSquare size={32} />
              </div>

              <h3 className="text-lg font-bold text-slate-900">
                Login to save & view history
              </h3>

              <p className="mt-2 max-w-xs text-sm leading-6 text-slate-500">
                You can chat with ShopPilot AI as a guest.
                Sign in to save your conversations and access
                them later.
              </p>

              <Link
                to="/login"
                onClick={closeChat}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-blue-700"
              >
                <LogIn size={17} />
                Login
              </Link>
            </div>
          ) : (
            <>
              <button
                onClick={handleNewChat}
                className="mb-4 flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-3 font-semibold text-white transition hover:bg-blue-700"
              >
                <Plus size={18} />
                Start New Chat
              </button>

              <h4 className="mb-3 text-xs font-bold uppercase tracking-wider text-slate-400">
                Recent Conversations
              </h4>

              {isLoading ? (
                <div className="flex justify-center py-10">
                  <Loader2
                    className="animate-spin text-blue-600"
                    size={25}
                  />
                </div>
              ) : conversations.length === 0 ? (
                <div className="py-10 text-center text-sm text-slate-500">
                  No previous conversations found.
                </div>
              ) : (
                <div className="space-y-2">
                  {conversations.map((conversation) => (
                    <button
                      key={conversation.id}
                      onClick={() =>
                        handleOpenConversation(conversation.id)
                      }
                      className={`flex w-full items-center gap-3 rounded-xl border p-3 text-left transition hover:bg-blue-50 ${
                        String(activeConversationId) ===
                        String(conversation.id)
                          ? "border-blue-300 bg-blue-50"
                          : "border-slate-100"
                      }`}
                    >
                      <MessageSquare
                        size={19}
                        className="shrink-0 text-blue-600"
                      />

                      <span className="min-w-0 flex-1 truncate text-sm font-medium text-slate-700">
                        {conversation.title || "New Conversation"}
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      ) : (
        <>
          {/* CHAT MESSAGES */}
          <div className="flex-1 space-y-4 overflow-y-auto bg-slate-50 p-4">
            {messages.length === 0 ? (
              <div className="flex min-h-full flex-col items-center justify-center py-5 text-center">
                <div className="mb-4 rounded-full bg-blue-50 p-5 text-blue-600">
                  <Sparkles size={35} />
                </div>

                <h3 className="text-xl font-bold text-slate-900">
                  Hi! How can I help you?
                </h3>

                <p className="mt-2 max-w-xs text-sm leading-6 text-slate-500">
                  I am your personal shopping assistant.
                  Tell me what you need, and I will help you
                  discover the right products.
                </p>

                {!isLoggedIn && (
                  <p className="mt-2 text-xs text-slate-500">
                    Guest mode: browsing and recommendations
                    are available. Login is needed for cart
                    and saved history.
                  </p>
                )}

                <div className="mt-6 w-full space-y-2">
                  {suggestions.map((item, index) => {
                    const Icon = item.icon;

                    return (
                      <button
                        key={index}
                        onClick={() => setInput(item.text)}
                        className="flex w-full items-center gap-3 rounded-xl border border-slate-200 bg-white p-3 text-left text-sm text-slate-700 transition hover:border-blue-300 hover:bg-blue-50"
                      >
                        <Icon
                          size={18}
                          className="shrink-0 text-blue-600"
                        />
                        <span>{item.text}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            ) : (
              <>
                {messages.map((message, index) => {
                  const isUser = message.role === "user";

                  const cards = Array.isArray(
                    message.product_cards
                  )
                    ? message.product_cards
                    : [];

                  return (
                    <div
                      key={`${index}-${message.role}`}
                      className={`flex items-start gap-2 ${
                        isUser
                          ? "justify-end"
                          : "justify-start"
                      }`}
                    >
                      {!isUser && (
                        <div className="mt-1 rounded-full bg-blue-100 p-2 text-blue-600">
                          <Bot size={17} />
                        </div>
                      )}

                      <div className="max-w-[88%] min-w-0">
                        <div
                          className={`whitespace-pre-wrap break-words rounded-2xl px-4 py-3 text-sm leading-6 ${
                            isUser
                              ? "rounded-br-sm bg-blue-600 text-white"
                              : "rounded-bl-sm border border-slate-200 bg-white text-slate-700"
                          }`}
                        >
                          {message.content}
                        </div>

                        {!isUser && cards.length > 0 && (
                          <div className="mt-3 space-y-3">
                            {cards.map((product) => (
                              <div
                                key={product.id}
                                className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
                              >
                                <ProductArtwork
                                  product={product}
                                  category={product.category}
                                  alt={`${product.name} product image`}
                                  className="h-36 w-full"
                                />

                                <div className="p-3">
                                  <h4 className="font-semibold text-slate-800">
                                    {product.name}
                                  </h4>

                                  {product.description && (
                                    <p className="mt-1 line-clamp-2 text-xs text-slate-500">
                                      {product.description}
                                    </p>
                                  )}

                                  {product.price != null && (
                                    <p className="mt-2 font-bold text-blue-700">
                                      ₹
                                      {Number(
                                        product.price
                                      ).toLocaleString("en-IN")}
                                    </p>
                                  )}

                                  <div className="mt-3 grid grid-cols-2 gap-2">
                                    <Link
                                      to={`/products/${product.id}`}
                                      className="rounded-lg border border-slate-200 px-3 py-2 text-center text-xs font-semibold text-slate-700 transition hover:border-blue-300 hover:text-blue-700"
                                    >
                                      Details
                                    </Link>
                                    {isLoggedIn ? (
                                      <button
                                        type="button"
                                        onClick={() => addRecommendedProduct(product)}
                                        disabled={cartActions[String(product.id)]?.loading}
                                        className="rounded-lg bg-blue-600 px-3 py-2 text-xs font-semibold text-white transition hover:bg-blue-700 disabled:opacity-60"
                                      >
                                        {cartActions[String(product.id)]?.loading
                                          ? "Adding…"
                                          : "Add to cart"}
                                      </button>
                                    ) : (
                                      <Link
                                        to="/login"
                                        onClick={closeChat}
                                        className="rounded-lg bg-blue-600 px-3 py-2 text-center text-xs font-semibold text-white transition hover:bg-blue-700"
                                      >
                                        Sign in to add
                                      </Link>
                                    )}
                                  </div>
                                  {cartActions[String(product.id)]?.message && (
                                    <p role="status" className="mt-2 text-xs text-slate-500">
                                      {cartActions[String(product.id)].message}
                                    </p>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}

                {isSending && (
                  <div className="flex items-center gap-2">
                    <div className="rounded-full bg-blue-100 p-2 text-blue-600">
                      <Bot size={17} />
                    </div>

                    <div className="flex items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-500">
                      <Loader2
                        size={16}
                        className="animate-spin text-blue-600"
                      />
                      ShopPilot AI is thinking...
                    </div>
                  </div>
                )}
              </>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* ERROR MESSAGE */}
          {error && (
            <div className="flex shrink-0 items-start gap-2 border-t border-red-100 bg-red-50 px-4 py-2 text-xs text-red-600">
              <AlertCircle size={16} className="shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {isLoggedIn && messages.length > 0 && (
            <div className="flex shrink-0 gap-2 border-t border-slate-200 bg-white px-3 py-2">
              <Link
                to="/cart"
                onClick={closeChat}
                className="flex-1 rounded-lg border border-slate-200 px-3 py-2 text-center text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                View cart
              </Link>
              <Link
                to={
                  checkoutCoupon
                    ? `/checkout?coupon=${encodeURIComponent(checkoutCoupon)}`
                    : "/checkout"
                }
                onClick={closeChat}
                className="flex-1 rounded-lg bg-blue-600 px-3 py-2 text-center text-xs font-semibold text-white hover:bg-blue-700"
              >
                Continue to checkout
              </Link>
            </div>
          )}

          {/* MESSAGE INPUT */}
          <form
            onSubmit={handleSendMessage}
            className="flex shrink-0 items-center gap-2 border-t border-slate-200 bg-white p-3"
          >
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(event) =>
                setInput(event.target.value)
              }
              placeholder="Ask me anything about shopping..."
              disabled={isSending}
              className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:bg-white disabled:cursor-not-allowed disabled:opacity-60"
            />

            <button
              type="submit"
              disabled={!input.trim() || isSending}
              aria-label="Send message"
              className="flex shrink-0 items-center justify-center rounded-xl bg-blue-600 p-3 text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {isSending ? (
                <Loader2
                  size={19}
                  className="animate-spin"
                />
              ) : (
                <Send size={19} />
              )}
            </button>
          </form>

          <div className="shrink-0 bg-white pb-2 text-center text-[10px] text-slate-400">
            Powered by ShopPilot AI
          </div>
        </>
      )}
    </div>
  );
}
