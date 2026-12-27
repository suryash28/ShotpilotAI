
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ShoppingCart,
  Trash2,
  Plus,
  Minus,
  ArrowLeft,
  Package,
  LoaderCircle,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import ProductArtwork from "../components/ProductArtwork";
import {
  getCarts,
  getCartDetails,
  updateCartItem,
  removeCartItem,
} from "../services/api";

export default function Cart() {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyItemId, setBusyItemId] = useState(null);

  const fetchCart = useCallback(async (showLoader = true) => {
    try {
      if (showLoader) setLoading(true);
      setError("");

      const response = await getCarts();
      const carts = Array.isArray(response.data) ? response.data : [];

      const activeCart = carts.find(
        (item) => String(item.status).toLowerCase() === "active"
      );

      if (!activeCart) {
        setCart(null);
        return;
      }

      const details = await getCartDetails(activeCart.id);
      setCart(details.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load your shopping cart."
      );
    } finally {
      if (showLoader) setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCart();
  }, [fetchCart]);

  const handleQuantityChange = async (item, change) => {
    const next = item.quantity + change;

    if (next < 0 || next > 10) return;

    try {
      setBusyItemId(item.cart_item_id);
      setError("");

      if (next === 0) {
        await removeCartItem(item.cart_item_id);
      } else {
        await updateCartItem(item.cart_item_id, next);
      }

      await fetchCart(false);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update your cart."
      );
    } finally {
      setBusyItemId(null);
    }
  };

  const handleRemoveItem = async (itemId) => {
    try {
      setBusyItemId(itemId);
      setError("");

      await removeCartItem(itemId);
      await fetchCart(false);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to remove this product."
      );
    } finally {
      setBusyItemId(null);
    }
  };

  const formatPrice = (amount) =>
    `₹${Number(amount || 0).toLocaleString("en-IN", {
      maximumFractionDigits: 2,
    })}`;

  if (loading) {
    return (
      <>
        <Navbar />
        <main className="flex min-h-[70vh] items-center justify-center bg-slate-50">
          <LoaderCircle
            className="animate-spin text-blue-600"
            size={40}
          />
        </main>
        <Footer />
      </>
    );
  }

  if (error && !cart) {
    return (
      <>
        <Navbar />
        <main className="flex min-h-[70vh] flex-col items-center justify-center bg-slate-50 px-5">
          <p className="font-semibold text-red-600">{error}</p>
          <button
            onClick={() => fetchCart()}
            className="mt-5 rounded-lg bg-blue-600 px-5 py-3 font-semibold text-white"
          >
            Try Again
          </button>
        </main>
        <Footer />
      </>
    );
  }

  if (!cart || !cart.items?.length) {
    return (
      <>
        <Navbar />
        <main className="flex min-h-[70vh] items-center justify-center bg-slate-50 px-5">
          <div className="max-w-md text-center">
            <ShoppingCart
              size={48}
              className="mx-auto text-blue-600"
            />
            <h1 className="mt-6 text-3xl font-extrabold text-slate-900">
              Your Shopping Cart
            </h1>
            <p className="mt-3 text-slate-500">
              Your cart is currently empty. Explore our products and
              find something you love.
            </p>
            <Link
              to="/products"
              className="mt-7 inline-flex rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white"
            >
              Explore Products
            </Link>
          </div>
        </main>
        <Footer />
      </>
    );
  }

  const items = cart.items;
  const subtotal = Number(cart.cart_total || 0);
  const totalQuantity = items.reduce(
    (sum, item) => sum + Number(item.quantity || 0),
    0
  );

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-slate-50 px-5 py-10">
        <div className="mx-auto max-w-7xl">
          <Link
            to="/products"
            className="mb-5 inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-blue-600"
          >
            <ArrowLeft size={17} />
            Continue Shopping
          </Link>

          <h1 className="text-3xl font-extrabold text-slate-900 md:text-4xl">
            Shopping Cart
          </h1>

          <p className="mt-2 mb-8 text-slate-500">
            You have {totalQuantity} item(s) in your cart.
          </p>

          {error && (
            <div className="mb-6 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600">
              {error}
            </div>
          )}

          <div className="grid items-start gap-8 lg:grid-cols-3">
            <div className="space-y-4 lg:col-span-2">
              {items.map((item) => {
                const busy = busyItemId === item.cart_item_id;

                return (
                  <div
                    key={item.cart_item_id}
                    className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
                  >
                    <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
                      <div className="flex items-start gap-4">
                        <ProductArtwork
                          product={{
                            id: item.product_id,
                            name: item.product_name,
                            image_url: item.image_url,
                          }}
                          category={item.category}
                          alt={`${item.product_name} product image`}
                          className="h-20 w-20 shrink-0 rounded-xl"
                        />

                        <div>
                          <h2 className="text-lg font-bold text-slate-900">
                            {item.product_name}
                          </h2>
                          <p className="mt-1 text-sm text-slate-500">
                            Variant: {item.variant_name}
                          </p>
                          <p className="mt-1 text-xs text-slate-400">
                            SKU: {item.sku}
                          </p>
                          <p className="mt-2 font-bold text-blue-600">
                            {formatPrice(item.price)}
                          </p>
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center justify-between gap-4 sm:justify-end">
                        <div className="inline-flex items-center rounded-lg border border-slate-200">
                          <button
                            onClick={() =>
                              handleQuantityChange(item, -1)
                            }
                            disabled={busy}
                            className="p-2 text-slate-600 hover:text-blue-600 disabled:opacity-40"
                            aria-label="Decrease quantity"
                          >
                            <Minus size={16} />
                          </button>

                          <span className="min-w-9 text-center font-semibold">
                            {item.quantity}
                          </span>

                          <button
                            onClick={() =>
                              handleQuantityChange(item, 1)
                            }
                            disabled={busy || item.quantity >= 10}
                            className="p-2 text-slate-600 hover:text-blue-600 disabled:opacity-40"
                            aria-label="Increase quantity"
                          >
                            <Plus size={16} />
                          </button>
                        </div>

                        <div className="text-right">
                          <p className="font-bold text-slate-900">
                            {formatPrice(item.total_price)}
                          </p>

                          <button
                            onClick={() =>
                              handleRemoveItem(item.cart_item_id)
                            }
                            disabled={busy}
                            className="mt-2 inline-flex items-center gap-1 text-sm font-semibold text-red-500 disabled:opacity-50"
                          >
                            <Trash2 size={15} />
                            Remove
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            <aside className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-bold text-slate-900">
                Order Summary
              </h2>

              <div className="mt-6 flex justify-between border-b border-slate-100 pb-5 text-sm text-slate-600">
                <span>Items ({totalQuantity})</span>
                <span>{formatPrice(subtotal)}</span>
              </div>

              <div className="mt-5 flex items-center justify-between">
                <span className="font-bold">Cart Total</span>
                <span className="text-2xl font-extrabold text-blue-600">
                  {formatPrice(subtotal)}
                </span>
              </div>

              <p className="mt-3 text-xs text-slate-400">
                Shipping charges, if applicable, will be confirmed
                during checkout.
              </p>

              <Link
                to="/checkout"
                className="mt-7 block w-full rounded-xl bg-blue-600 px-5 py-3 text-center font-bold text-white transition hover:bg-blue-700"
              >
                Proceed to Checkout
              </Link>

              <Link
                to="/products"
                className="mt-4 block text-center text-sm font-semibold text-blue-600 hover:underline"
              >
                Continue Shopping
              </Link>
            </aside>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
