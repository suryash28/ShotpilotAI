
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Package,
  ShoppingBag,
  LoaderCircle,
  ArrowRight,
  ClipboardList,
} from "lucide-react";

import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import { getOrders } from "../services/api";

export default function Account() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchOrders = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await getOrders();
        setOrders(
          Array.isArray(response.data) ? response.data : []
        );
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            "Unable to load your order history."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchOrders();
  }, []);

  const formatPrice = (amount) =>
    `₹${Number(amount || 0).toLocaleString("en-IN", {
      maximumFractionDigits: 2,
    })}`;

  const formatDate = (value) => {
    if (!value) return "Date unavailable";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "Date unavailable";

    return date.toLocaleDateString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  };

  const getStatusStyle = (status) => {
    const value = String(status || "").toLowerCase();

    if (value === "delivered") {
      return "bg-green-50 text-green-700";
    }

    if (value === "cancelled") {
      return "bg-red-50 text-red-700";
    }

    if (value === "confirmed" || value === "processing") {
      return "bg-blue-50 text-blue-700";
    }

    return "bg-amber-50 text-amber-700";
  };

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-slate-50 px-5 py-10">
        <div className="mx-auto max-w-6xl">
          <div className="mb-9">
            <p className="font-semibold text-blue-600">
              My Account
            </p>

            <h1 className="mt-2 text-3xl font-extrabold text-slate-900 md:text-4xl">
              My Orders
            </h1>

            <p className="mt-2 text-slate-500">
              View and track your ShopPilot-AI purchases.
            </p>
          </div>

          {loading ? (
            <div className="flex min-h-[40vh] items-center justify-center">
              <LoaderCircle
                size={40}
                className="animate-spin text-blue-600"
              />
            </div>
          ) : error ? (
            <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-center">
              <p className="font-semibold text-red-600">{error}</p>

              <button
                onClick={() => window.location.reload()}
                className="mt-4 rounded-lg bg-blue-600 px-5 py-2.5 font-semibold text-white hover:bg-blue-700"
              >
                Try Again
              </button>
            </div>
          ) : orders.length === 0 ? (
            <div className="rounded-2xl border border-slate-200 bg-white px-6 py-14 text-center shadow-sm">
              <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-blue-50">
                <ShoppingBag
                  size={30}
                  className="text-blue-600"
                />
              </div>

              <h2 className="mt-5 text-2xl font-bold text-slate-900">
                No Orders Yet
              </h2>

              <p className="mx-auto mt-2 max-w-md text-slate-500">
                You haven't placed any orders yet. Explore our
                products and find something you love.
              </p>

              <Link
                to="/products"
                className="mt-7 inline-flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white transition hover:bg-blue-700"
              >
                Explore Products
                <ArrowRight size={18} />
              </Link>
            </div>
          ) : (
            <div className="space-y-5">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-600">
                <ClipboardList size={18} />
                {orders.length} order(s) found
              </div>

              {orders.map((order) => (
                <article
                  key={order.id}
                  className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:shadow-md"
                >
                  <div className="flex flex-col justify-between gap-5 md:flex-row md:items-center">
                    <div>
                      <div className="flex flex-wrap items-center gap-3">
                        <h2 className="text-lg font-bold text-slate-900">
                          Order #{order.id}
                        </h2>

                        <span
                          className={`rounded-full px-3 py-1 text-xs font-bold capitalize ${getStatusStyle(
                            order.status
                          )}`}
                        >
                          {order.status || "Pending"}
                        </span>
                      </div>

                      <p className="mt-2 text-sm text-slate-500">
                        Placed on: {formatDate(order.created_at)}
                      </p>

                      <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm text-slate-500">
                        <span>
                          Payment:{" "}
                          <strong className="font-semibold uppercase text-slate-700">
                            {order.payment_method || "COD"}
                          </strong>
                        </span>

                        <span>
                          Payment Status:{" "}
                          <strong className="font-semibold capitalize text-slate-700">
                            {order.payment_status || "Pending"}
                          </strong>
                        </span>
                      </div>

                      {order.city && (
                        <p className="mt-2 text-sm text-slate-500">
                          Delivery: {order.city}
                          {order.state ? `, ${order.state}` : ""}
                        </p>
                      )}
                    </div>

                    <div className="flex items-center justify-between gap-5 border-t border-slate-100 pt-4 md:border-0 md:pt-0">
                      <div>
                        <p className="text-xs text-slate-500">
                          Order Total
                        </p>

                        <p className="mt-1 text-xl font-extrabold text-blue-600">
                          {formatPrice(order.total_amount)}
                        </p>
                      </div>

                      <Link
                        to={`/order-confirmation/${order.id}`}
                        className="inline-flex items-center gap-2 rounded-lg border border-blue-200 px-4 py-2.5 text-sm font-semibold text-blue-600 transition hover:bg-blue-50"
                      >
                        View Details
                        <ArrowRight size={16} />
                      </Link>
                    </div>
                  </div>

                  {Array.isArray(order.items) && (
                    <div className="mt-5 flex items-center gap-2 border-t border-slate-100 pt-4 text-sm text-slate-500">
                      <Package size={17} />
                      {order.items.length} product line(s)
                    </div>
                  )}
                </article>
              ))}
            </div>
          )}
        </div>
      </main>

      <Footer />
    </>
  );
}
