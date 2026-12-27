
import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  ArrowLeft,
  LoaderCircle,
  ShieldCheck,
  MapPin,
  ShoppingBag,
} from "lucide-react";

import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import {
  getCarts,
  getCartDetails,
  checkoutCart,
  applyCoupon,
} from "../services/api";
import ProductArtwork from "../components/ProductArtwork";

const initialForm = {
  full_name: "",
  phone: "",
  address_line: "",
  city: "",
  state: "",
  postal_code: "",
  country: "India",
  payment_method: "cod",
  coupon_code: "",
};

export default function Checkout() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [cart, setCart] = useState(null);
  const [form, setForm] = useState(() => ({
    ...initialForm,
    coupon_code: searchParams.get("coupon") || "",
  }));
  const [couponPreview, setCouponPreview] = useState(null);
  const [couponMessage, setCouponMessage] = useState("");
  const [couponBusy, setCouponBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadCart = async () => {
      try {
        setLoading(true);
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

        if (!details.data.items?.length) {
          setCart(null);
          return;
        }

        setCart(details.data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            "Unable to load checkout details."
        );
      } finally {
        setLoading(false);
      }
    };

    loadCart();
  }, []);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    if (name === "coupon_code") {
      setCouponPreview(null);
      setCouponMessage("");
    }
  };

  const handleApplyCoupon = async () => {
    const code = form.coupon_code.trim();
    if (!code || !cart) return;

    try {
      setCouponBusy(true);
      setCouponMessage("");
      const response = await applyCoupon(cart.cart_id, code);
      setCouponPreview(response.data);
      setCouponMessage(response.data.message || "Coupon applied.");
    } catch (err) {
      setCouponPreview(null);
      setCouponMessage(
        err.response?.data?.detail || "This coupon could not be applied."
      );
    } finally {
      setCouponBusy(false);
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!cart) {
      setError("Your cart is empty. Add products before checkout.");
      return;
    }

    try {
      setSubmitting(true);
      setError("");

      const checkoutData = {
        ...form,
        coupon_code: form.coupon_code.trim() || null,
      };

      const response = await checkoutCart(
        cart.cart_id,
        checkoutData
      );

      navigate(`/order-confirmation/${response.data.id}`);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Checkout failed. Please check your details and try again."
      );
    } finally {
      setSubmitting(false);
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
            size={40}
            className="animate-spin text-blue-600"
          />
        </main>
        <Footer />
      </>
    );
  }

  if (!cart) {
    return (
      <>
        <Navbar />
        <main className="flex min-h-[70vh] flex-col items-center justify-center bg-slate-50 px-5 text-center">
          <ShoppingBag size={48} className="text-blue-600" />
          <h1 className="mt-5 text-2xl font-extrabold text-slate-900">
            No Active Cart Found
          </h1>
          <p className="mt-2 max-w-md text-slate-500">
            Add products to your shopping cart before proceeding to checkout.
          </p>
          {error && (
            <p className="mt-3 text-sm text-red-600">{error}</p>
          )}
          <Link
            to="/products"
            className="mt-6 rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white hover:bg-blue-700"
          >
            Explore Products
          </Link>
        </main>
        <Footer />
      </>
    );
  }

  const items = cart.items || [];
  const subtotal = Number(cart.cart_total || 0);
  const couponStillMatches =
    couponPreview?.coupon_code === form.coupon_code.trim().toUpperCase();
  const discount = couponStillMatches
    ? Number(couponPreview.discount_amount || 0)
    : 0;
  const orderTotal = couponStillMatches
    ? Number(couponPreview.final_amount || subtotal)
    : subtotal;

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-slate-50 px-5 py-10">
        <div className="mx-auto max-w-7xl">
          <Link
            to="/cart"
            className="mb-6 inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-blue-600"
          >
            <ArrowLeft size={17} />
            Back to Cart
          </Link>

          <h1 className="text-3xl font-extrabold text-slate-900 md:text-4xl">
            Checkout
          </h1>
          <p className="mt-2 mb-8 text-slate-500">
            Enter your delivery details to place your order.
          </p>

          {error && (
            <div className="mb-6 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="grid items-start gap-8 lg:grid-cols-3">
              <div className="space-y-7 lg:col-span-2">
                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <div className="mb-6 flex items-center gap-3">
                    <div className="rounded-lg bg-blue-50 p-2 text-blue-600">
                      <MapPin size={21} />
                    </div>
                    <div>
                      <h2 className="text-xl font-bold text-slate-900">
                        Delivery Address
                      </h2>
                      <p className="text-sm text-slate-500">
                        Where should we deliver your order?
                      </p>
                    </div>
                  </div>

                  <div className="grid gap-5 sm:grid-cols-2">
                    <div className="sm:col-span-2">
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        Full Name *
                      </label>
                      <input
                        type="text"
                        name="full_name"
                        value={form.full_name}
                        onChange={handleChange}
                        required
                        minLength={2}
                        maxLength={100}
                        autoComplete="name"
                        placeholder="Enter your full name"
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>

                    <div className="sm:col-span-2">
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        Phone Number *
                      </label>
                      <input
                        type="tel"
                        name="phone"
                        value={form.phone}
                        onChange={handleChange}
                        required
                        minLength={10}
                        maxLength={15}
                        pattern="[0-9+ -]{10,15}"
                        autoComplete="tel"
                        placeholder="Enter your phone number"
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>

                    <div className="sm:col-span-2">
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        Address *
                      </label>
                      <textarea
                        name="address_line"
                        value={form.address_line}
                        onChange={handleChange}
                        required
                        minLength={5}
                        maxLength={500}
                        rows={3}
                        autoComplete="street-address"
                        placeholder="House number, street, area, landmark"
                        className="w-full resize-y rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>

                    <div>
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        City *
                      </label>
                      <input
                        type="text"
                        name="city"
                        value={form.city}
                        onChange={handleChange}
                        required
                        autoComplete="address-level2"
                        placeholder="City"
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>

                    <div>
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        State *
                      </label>
                      <input
                        type="text"
                        name="state"
                        value={form.state}
                        onChange={handleChange}
                        required
                        autoComplete="address-level1"
                        placeholder="State"
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>

                    <div>
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        PIN Code *
                      </label>
                      <input
                        type="text"
                        name="postal_code"
                        value={form.postal_code}
                        onChange={handleChange}
                        required
                        minLength={6}
                        maxLength={10}
                        pattern="[0-9A-Za-z -]{6,10}"
                        autoComplete="postal-code"
                        placeholder="PIN Code"
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>

                    <div>
                      <label className="mb-2 block text-sm font-semibold text-slate-700">
                        Country *
                      </label>
                      <input
                        type="text"
                        name="country"
                        value={form.country}
                        onChange={handleChange}
                        required
                        autoComplete="country-name"
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />
                    </div>
                  </div>
                </section>

                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-xl font-bold text-slate-900">
                    Payment Method
                  </h2>

                  <label className="mt-5 flex cursor-pointer items-start gap-3 rounded-xl border border-blue-200 bg-blue-50 p-4">
                    <input
                      type="radio"
                      name="payment_method"
                      value="cod"
                      checked={form.payment_method === "cod"}
                      onChange={handleChange}
                      className="mt-1 h-4 w-4 accent-blue-600"
                    />
                    <span>
                      <span className="block font-semibold text-slate-900">
                        Cash on Delivery
                      </span>
                      <span className="mt-1 block text-sm text-slate-500">
                        Pay when your order is delivered.
                      </span>
                    </span>
                  </label>

                  <div className="mt-4 flex items-center gap-2 text-sm text-slate-500">
                    <ShieldCheck size={18} className="text-green-600" />
                    Your order details are submitted securely.
                  </div>
                </section>

                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-xl font-bold text-slate-900">
                    Coupon Code
                  </h2>
                  <p className="mt-1 text-sm text-slate-500">
                    Have a coupon? Enter it below.
                  </p>
                  <div className="mt-4 flex flex-col gap-2 sm:flex-row">
                    <input
                      type="text"
                      name="coupon_code"
                      value={form.coupon_code}
                      onChange={handleChange}
                      placeholder="Enter coupon code"
                      autoComplete="off"
                      className="min-w-0 flex-1 rounded-xl border border-slate-300 px-4 py-3 uppercase outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                    />
                    <button
                      type="button"
                      onClick={handleApplyCoupon}
                      disabled={!form.coupon_code.trim() || couponBusy}
                      className="rounded-xl border border-blue-200 bg-blue-50 px-5 py-3 text-sm font-bold text-blue-700 transition hover:bg-blue-100 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                      {couponBusy ? "Checking…" : "Apply code"}
                    </button>
                  </div>
                  {couponMessage && (
                    <p
                      role="status"
                      className={`mt-3 text-sm font-medium ${
                        couponPreview ? "text-emerald-700" : "text-rose-600"
                      }`}
                    >
                      {couponMessage}
                    </p>
                  )}
                </section>
              </div>

              <aside className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-xl font-bold text-slate-900">
                  Order Summary
                </h2>

                <div className="mt-5 space-y-4">
                  {items.map((item) => (
                    <div
                      key={item.cart_item_id}
                      className="flex items-center justify-between gap-3 text-sm"
                    >
                      <ProductArtwork
                        product={{
                          id: item.product_id,
                          name: item.product_name,
                          image_url: item.image_url,
                        }}
                        category={item.category}
                        alt={`${item.product_name} product image`}
                        className="h-12 w-12 shrink-0 rounded-lg"
                      />
                      <div>
                        <p className="font-semibold text-slate-800">
                          {item.product_name}
                        </p>
                        <p className="mt-1 text-xs text-slate-500">
                          {item.variant_name} × {item.quantity}
                        </p>
                      </div>
                      <span className="whitespace-nowrap font-semibold text-slate-800">
                        {formatPrice(item.total_price)}
                      </span>
                    </div>
                  ))}
                </div>

                <div className="mt-6 border-t border-slate-100 pt-5">
                  <div className="flex justify-between text-sm text-slate-600">
                    <span>Subtotal</span>
                    <span>{formatPrice(subtotal)}</span>
                  </div>

                  {discount > 0 && (
                    <div className="mt-3 flex justify-between text-sm font-medium text-emerald-700">
                      <span>Coupon discount</span>
                      <span>−{formatPrice(discount)}</span>
                    </div>
                  )}

                  <div className="mt-4 flex justify-between text-sm text-slate-600">
                    <span>Shipping</span>
                    <span>Calculated if applicable</span>
                  </div>

                  <div className="mt-5 flex justify-between border-t border-slate-100 pt-5">
                    <span className="font-bold text-slate-900">
                      Order Total
                    </span>
                    <span className="text-2xl font-extrabold text-blue-600">
                      {formatPrice(orderTotal)}
                    </span>
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={submitting || !items.length}
                  className="mt-7 flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 font-bold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {submitting ? (
                    <>
                      <LoaderCircle size={19} className="animate-spin" />
                      Placing Order...
                    </>
                  ) : (
                    "Place Order"
                  )}
                </button>

                <p className="mt-4 text-center text-xs text-slate-400">
                  By placing your order, you confirm that your delivery
                  details are correct.
                </p>
              </aside>
            </div>
          </form>
        </div>
      </main>

      <Footer />
    </>
  );
}
