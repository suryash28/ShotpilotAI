
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  CheckCircle,
  Package,
  MapPin,
  CreditCard,
  LoaderCircle,
  ShoppingBag,
} from "lucide-react";

import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import { getOrderById } from "../services/api";

export default function OrderConfirmation() {
  const { orderId } = useParams();

  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchOrder = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await getOrderById(orderId);
        setOrder(response.data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            "Unable to load your order details."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchOrder();
  }, [orderId]);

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

  if (error || !order) {
    return (
      <>
        <Navbar />
        <main className="flex min-h-[70vh] flex-col items-center justify-center bg-slate-50 px-5 text-center">
          <Package size={48} className="text-slate-400" />
          <h1 className="mt-5 text-2xl font-extrabold text-slate-900">
            Order Not Found
          </h1>
          <p className="mt-2 text-slate-500">
            {error || "We could not find this order."}
          </p>
          <Link
            to="/products"
            className="mt-6 rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white hover:bg-blue-700"
          >
            Continue Shopping
          </Link>
        </main>
        <Footer />
      </>
    );
  }

  const items = order.items || [];
  const fullAddress = [
    order.address_line,
    order.city,
    order.state,
    order.postal_code,
    order.country,
  ]
    .filter(Boolean)
    .join(", ");

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-slate-50 px-5 py-12">
        <div className="mx-auto max-w-4xl">
          <section className="rounded-2xl border border-slate-200 bg-white p-7 text-center shadow-sm md:p-10">
            <CheckCircle
              size={64}
              className="mx-auto text-green-500"
            />

            <h1 className="mt-5 text-3xl font-extrabold text-slate-900 md:text-4xl">
              Order Placed Successfully!
            </h1>

            <p className="mx-auto mt-3 max-w-xl text-slate-500">
              Thank you for shopping with ShopPilot-AI. Your order has
              been received and is being processed.
            </p>

            <div className="mt-7 inline-block rounded-xl bg-blue-50 px-6 py-4">
              <p className="text-sm text-slate-500">Order ID</p>
              <p className="mt-1 text-xl font-extrabold text-blue-600">
                #{order.id}
              </p>
            </div>

            <div className="mt-7 flex flex-wrap justify-center gap-3">
              <span className="rounded-full bg-green-50 px-4 py-2 text-sm font-semibold capitalize text-green-700">
                Status: {order.status}
              </span>

              <span className="rounded-full bg-amber-50 px-4 py-2 text-sm font-semibold capitalize text-amber-700">
                Payment: {order.payment_status || "Pending"}
              </span>
            </div>
          </section>

          <div className="mt-7 grid gap-7 md:grid-cols-2">
            <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex items-center gap-3">
                <Package size={22} className="text-blue-600" />
                <h2 className="text-lg font-bold text-slate-900">
                  Order Items
                </h2>
              </div>

              <div className="mt-5 space-y-4">
                {items.length ? (
                  items.map((item) => (
                    <div
                      key={item.id}
                      className="flex items-center justify-between gap-4 border-b border-slate-100 pb-4 last:border-0"
                    >
                      <div>
                        <p className="font-semibold text-slate-800">
                          Product Variant #{item.product_variant_id}
                        </p>
                        <p className="mt-1 text-sm text-slate-500">
                          Quantity: {item.quantity}
                        </p>
                        <p className="mt-1 text-sm text-slate-500">
                          Unit Price: {formatPrice(item.price)}
                        </p>
                      </div>

                      <p className="whitespace-nowrap font-bold text-slate-900">
                        {formatPrice(item.total_price)}
                      </p>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-slate-500">
                    No item details are available.
                  </p>
                )}
              </div>

              <div className="mt-5 flex justify-between border-t border-slate-100 pt-5">
                <span className="font-bold text-slate-900">
                  Order Total
                </span>
                <span className="text-xl font-extrabold text-blue-600">
                  {formatPrice(order.total_amount)}
                </span>
              </div>
            </section>

            <div className="space-y-7">
              <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <div className="flex items-center gap-3">
                  <MapPin size={22} className="text-blue-600" />
                  <h2 className="text-lg font-bold text-slate-900">
                    Delivery Address
                  </h2>
                </div>

                <div className="mt-5 text-sm leading-6 text-slate-600">
                  <p className="font-semibold text-slate-900">
                    {order.full_name}
                  </p>
                  <p>{fullAddress || "Address not available"}</p>
                  {order.phone && <p>Phone: {order.phone}</p>}
                </div>
              </section>

              <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                <div className="flex items-center gap-3">
                  <CreditCard size={22} className="text-blue-600" />
                  <h2 className="text-lg font-bold text-slate-900">
                    Payment Details
                  </h2>
                </div>

                <div className="mt-5 space-y-3 text-sm">
                  <div className="flex justify-between gap-3">
                    <span className="text-slate-500">Payment Method</span>
                    <span className="font-semibold uppercase text-slate-800">
                      {order.payment_method || "COD"}
                    </span>
                  </div>

                  <div className="flex justify-between gap-3">
                    <span className="text-slate-500">Payment Status</span>
                    <span className="font-semibold capitalize text-slate-800">
                      {order.payment_status || "Pending"}
                    </span>
                  </div>
                </div>
              </section>
            </div>
          </div>

          <div className="mt-8 flex flex-wrap justify-center gap-4">
            <Link
              to="/account"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-6 py-3 font-semibold text-slate-700 transition hover:border-blue-600 hover:text-blue-600"
            >
              <ShoppingBag size={18} />
              View My Orders
            </Link>

            <Link
              to="/products"
              className="rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white transition hover:bg-blue-700"
            >
              Continue Shopping
            </Link>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
