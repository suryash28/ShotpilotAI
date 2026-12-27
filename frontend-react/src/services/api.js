
import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 30000,
});

// --------------------------------------------------
// AUTHENTICATION INTERCEPTOR
// --------------------------------------------------

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

// --------------------------------------------------
// RESPONSE INTERCEPTOR
// --------------------------------------------------

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Keep existing login flow intact.
      console.warn("Authentication required.");
    }

    return Promise.reject(error);
  }
);

export default api;


// --------------------------------------------------
// PRODUCTS
// --------------------------------------------------

export const getProducts = (params = {}) =>
  api.get("/products/", { params });

export const getProductById = (productId) =>
  api.get(`/products/${productId}`);


// --------------------------------------------------
// CATEGORIES
// --------------------------------------------------

export const getCategories = () =>
  api.get("/categories/");


// --------------------------------------------------
// PRODUCT VARIANTS
// --------------------------------------------------

export const getProductVariants = (productId) =>
  api.get(`/product-variants/product/${productId}`);


// --------------------------------------------------
// AUTHENTICATION
// --------------------------------------------------

export const registerUser = (userData) =>
  api.post("/auth/register", userData);

export const loginUser = (credentials) =>
  api.post("/auth/login", credentials);

export const getCurrentUser = () =>
  api.get("/auth/me");


// --------------------------------------------------
// CART
// --------------------------------------------------

export const createCart = (customerId) =>
  api.post("/carts/", {
    customer_id: String(customerId),
  });

export const getCarts = () =>
  api.get("/carts/");

export const getCartDetails = (cartId) =>
  api.get(`/carts/${cartId}/details`);


// --------------------------------------------------
// CART ITEMS
// --------------------------------------------------

export const addToCart = (cartData) =>
  api.post("/cart-items/", cartData);

export const getCartItems = (cartId) =>
  api.get(`/cart-items/cart/${cartId}`);

export const updateCartItem = (itemId, quantity) =>
  api.put(`/cart-items/${itemId}`, { quantity });

export const removeCartItem = (itemId) =>
  api.delete(`/cart-items/${itemId}`);


// --------------------------------------------------
// ORDERS
// --------------------------------------------------

export const checkoutCart = (cartId, checkoutData) =>
  api.post(`/orders/checkout/${cartId}`, checkoutData);

export const applyCoupon = (cartId, code) =>
  api.post("/coupons/apply", { code }, { params: { cart_id: cartId } });

export const getOrders = () =>
  api.get("/orders/");

export const getOrderById = (orderId) =>
  api.get(`/orders/${orderId}`);


// --------------------------------------------------
// AI ASSISTANT - CONVERSATIONS
// --------------------------------------------------

// Create a new AI conversation.
export const createAIConversation = (title = "New Conversation") =>
  api.post("/ai/conversations", { title });

// Get all conversations of logged-in user.
export const getAIConversations = () =>
  api.get("/ai/conversations");

// Get a particular conversation.
export const getAIConversationById = (conversationId) =>
  api.get(`/ai/conversations/${conversationId}`);


// --------------------------------------------------
// --------------------------------------------------
// AI ASSISTANT - CHAT
// --------------------------------------------------

// Send message to ShopPilot AI Agent.
// Supports both guest and authenticated users.
export const sendAIMessage = (conversationId, message) =>
  api.post("/ai/chat", {
    conversation_id: conversationId ?? null,
    message,
  });
