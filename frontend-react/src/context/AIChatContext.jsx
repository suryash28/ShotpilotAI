import {
  createContext,
  useContext,
  useState,
  useCallback,
} from "react";

import {
  createAIConversation,
  getAIConversations,
  getAIConversationById,
  sendAIMessage,
} from "../services/api";

const AIChatContext = createContext(null);

const ACTIVE_CHAT_KEY = "active_ai_conversation_id";
const CHAT_OPEN_KEY = "shoppilot_ai_chat_open";

export function AIChatProvider({ children }) {
  const [isChatOpen, setIsChatOpen] = useState(
    () => localStorage.getItem(CHAT_OPEN_KEY) === "true"
  );

  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(
    () => localStorage.getItem(ACTIVE_CHAT_KEY) || null
  );
  const [messages, setMessages] = useState([]);
  const [productCards, setProductCards] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState(null);

  const isAuthenticated = useCallback(
    () => Boolean(localStorage.getItem("access_token")),
    []
  );

  const openChat = useCallback(() => {
    localStorage.setItem(CHAT_OPEN_KEY, "true");
    setIsChatOpen(true);
  }, []);

  const closeChat = useCallback(() => {
    localStorage.setItem(CHAT_OPEN_KEY, "false");
    setIsChatOpen(false);
  }, []);

  // History is available only to authenticated users.
  const loadConversations = useCallback(async () => {
    if (!isAuthenticated()) {
      setConversations([]);
      setError(null);
      return [];
    }

    try {
      setIsLoading(true);
      setError(null);

      const response = await getAIConversations();
      const conversationList = response.data?.conversations || [];
      setConversations(conversationList);
      return conversationList;
    } catch (err) {
      console.error("Conversation loading error:", err);
      setError(
        err.response?.data?.detail || "Unable to load conversations."
      );
      return [];
    } finally {
      setIsLoading(false);
    }
  }, [isAuthenticated]);

  const startNewConversation = useCallback(async () => {
    if (!isAuthenticated()) {
      setActiveConversationId(null);
      setMessages([]);
      setProductCards([]);
      setError(null);
      localStorage.removeItem(ACTIVE_CHAT_KEY);
      return null;
    }

    try {
      setIsLoading(true);
      setError(null);

      const response = await createAIConversation();
      const newConversation = response.data?.conversation;

      if (!newConversation) {
        throw new Error("Invalid conversation response.");
      }

      setConversations((previous) => [
        newConversation,
        ...previous.filter(
          (item) => String(item.id) !== String(newConversation.id)
        ),
      ]);
      setActiveConversationId(newConversation.id);
      localStorage.setItem(ACTIVE_CHAT_KEY, String(newConversation.id));
      setMessages(newConversation.messages || []);
      setProductCards([]);

      return newConversation;
    } catch (err) {
      console.error("New conversation error:", err);
      setError(
        err.response?.data?.detail ||
          "Unable to create a new conversation."
      );
      return null;
    } finally {
      setIsLoading(false);
    }
  }, [isAuthenticated]);

  const openConversation = useCallback(
    async (conversationId) => {
      if (!isAuthenticated()) {
        setError("Login to view your saved conversations.");
        return null;
      }

      try {
        setIsLoading(true);
        setError(null);

        const response = await getAIConversationById(conversationId);
        const conversation = response.data?.conversation;

        if (!conversation) {
          throw new Error("Conversation not found.");
        }

        setActiveConversationId(conversation.id);
        localStorage.setItem(ACTIVE_CHAT_KEY, String(conversation.id));
        setMessages(conversation.messages || []);
        setProductCards([]);
        return conversation;
      } catch (err) {
        console.error("Conversation history error:", err);
        setError(
          err.response?.data?.detail || "Unable to load conversation."
        );
        return null;
      } finally {
        setIsLoading(false);
      }
    },
    [isAuthenticated]
  );

  const sendMessage = useCallback(
    async (message) => {
      const userMessage = message.trim();
      if (!userMessage || isSending) return null;

      const authenticated = isAuthenticated();
      let conversationId = authenticated ? activeConversationId : null;

      setError(null);
      setIsSending(true);
      setProductCards([]);

      // Logged-in users get a persistent conversation.
      if (authenticated && !conversationId) {
        try {
          const response = await createAIConversation();
          const newConversation = response.data?.conversation;

          if (!newConversation) {
            throw new Error("Unable to create conversation.");
          }

          conversationId = newConversation.id;
          setActiveConversationId(conversationId);
          localStorage.setItem(ACTIVE_CHAT_KEY, String(conversationId));
          setConversations((previous) => [
            newConversation,
            ...previous.filter(
              (item) => String(item.id) !== String(conversationId)
            ),
          ]);
        } catch (err) {
          console.error("Conversation creation error:", err);
          setError(
            err.response?.data?.detail ||
              "Unable to start a conversation. Please try again."
          );
          setIsSending(false);
          return null;
        }
      }

      const optimisticMessage = {
        role: "user",
        content: userMessage,
      };
      setMessages((previous) => [...previous, optimisticMessage]);

      try {
        // Guest conversationId is null; backend keeps chat temporary.
        const response = await sendAIMessage(conversationId, userMessage);
        const assistantResponse = response.data?.response;

        if (typeof assistantResponse !== "string") {
          throw new Error("Invalid AI response.");
        }

        const returnedProductCards = Array.isArray(
          response.data?.product_cards
        )
          ? response.data.product_cards
          : [];

        const returnedMessages = Array.isArray(response.data?.messages)
          ? [...response.data.messages]
          : null;
        const checkoutCoupon = response.data?.coupon_code || null;

        if (returnedMessages) {
          for (
            let index = returnedMessages.length - 1;
            index >= 0;
            index -= 1
          ) {
            if (returnedMessages[index]?.role === "assistant") {
              returnedMessages[index] = {
                ...returnedMessages[index],
                product_cards: returnedProductCards,
                checkout_coupon: checkoutCoupon,
              };
              break;
            }
          }
          setMessages(returnedMessages);
        } else {
          setMessages((previous) => [
            ...previous,
            {
              role: "assistant",
              content: assistantResponse,
              product_cards: returnedProductCards,
              checkout_coupon: checkoutCoupon,
            },
          ]);
        }

        setProductCards(returnedProductCards);

        if (authenticated && conversationId) {
          setConversations((previous) => {
            const existing = previous.find(
              (item) => String(item.id) === String(conversationId)
            );
            const updated = {
              ...(existing || {}),
              id: conversationId,
              title:
                existing?.title && existing.title !== "New Conversation"
                  ? existing.title
                  : userMessage.slice(0, 60),
              updated_at: new Date().toISOString(),
            };
            return [
              updated,
              ...previous.filter(
                (item) => String(item.id) !== String(conversationId)
              ),
            ];
          });
        }

        return assistantResponse;
      } catch (err) {
        console.error("AI message error:", err);
        setMessages((previous) => previous.slice(0, -1));
        setProductCards([]);
        setError(
          err.response?.data?.detail ||
            "Something went wrong. Please try again."
        );
        return null;
      } finally {
        setIsSending(false);
      }
    },
    [activeConversationId, isSending, isAuthenticated]
  );

  const clearCurrentChat = useCallback(() => {
    setActiveConversationId(null);
    setMessages([]);
    setProductCards([]);
    setError(null);
    localStorage.removeItem(ACTIVE_CHAT_KEY);
  }, []);

  return (
    <AIChatContext.Provider
      value={{
        isChatOpen,
        openChat,
        closeChat,
        conversations,
        activeConversationId,
        messages,
        productCards,
        isLoading,
        isSending,
        error,
        loadConversations,
        startNewConversation,
        openConversation,
        sendMessage,
        clearCurrentChat,
      }}
    >
      {children}
    </AIChatContext.Provider>
  );
}

export function useAIChat() {
  const context = useContext(AIChatContext);

  if (!context) {
    throw new Error("useAIChat must be used inside AIChatProvider");
  }

  return context;
}
