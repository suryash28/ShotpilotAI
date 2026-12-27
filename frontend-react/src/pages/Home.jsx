
import { useEffect, useState } from "react";

import Navbar from "../components/Navbar";
import Hero from "../components/Hero";
import CategorySection from "../components/CategorySection";
import ProductCard from "../components/ProductCard";
import Footer from "../components/Footer";

import { Sparkles } from "lucide-react";
import { getProducts, getCategories } from "../services/api";
import { useAIChat } from "../context/AIChatContext";

export default function Home() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const { openChat } = useAIChat();

  useEffect(() => {
    const fetchHomeData = async () => {
      try {
        setLoading(true);
        setError("");

        const [productResponse, categoryResponse] = await Promise.all([
          getProducts({ page: 1, limit: 8 }),
          getCategories(),
        ]);

        setCategories(categoryResponse.data);

        const categoryMap = Object.fromEntries(
          categoryResponse.data.map((category) => [
            category.id,
            category.name,
          ])
        );

        const fetchedProducts = productResponse.data.items.map((product) => ({
          ...product,
          category: categoryMap[product.category_id] || "General",
        }));

        setProducts(fetchedProducts);
      } catch (err) {
        console.error("Home data loading failed:", err);

        setError(
          "Unable to load products. Please check your connection and try again."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchHomeData();
  }, []);

  return (
    <div className="min-h-screen bg-white">
      <Navbar />

      <main>
        <Hero />

        <CategorySection />

        <section className="mx-auto max-w-7xl px-5 pb-20">
          <div className="mb-9 flex items-end justify-between">
            <div>
              <p className="text-sm font-semibold uppercase tracking-widest text-blue-600">
                Handpicked for you
              </p>

              <h2 className="mt-2 text-3xl font-bold text-slate-900">
                Featured Products
              </h2>

              <p className="mt-2 text-slate-500">
                Explore products from our collection.
              </p>
            </div>

            <a
              href="/products"
              className="hidden text-sm font-semibold text-blue-600 sm:block"
            >
              View all →
            </a>
          </div>

          {loading && (
            <div className="py-16 text-center text-slate-500">
              Loading products...
            </div>
          )}

          {!loading && error && (
            <div className="rounded-xl bg-red-50 p-6 text-center text-red-600">
              <p>{error}</p>

              <button
                onClick={() => window.location.reload()}
                className="mt-4 rounded-lg bg-blue-600 px-5 py-2 text-sm font-semibold text-white"
              >
                Try Again
              </button>
            </div>
          )}

          {!loading && !error && products.length === 0 && (
            <div className="py-16 text-center text-slate-500">
              No products available right now.
            </div>
          )}

          {!loading && !error && products.length > 0 && (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
              {products.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          )}
        </section>

        {/* AI Assistant Banner */}
        <section
          id="ai-assistant"
          className="mx-auto mb-20 max-w-7xl px-5"
        >
          <div className="flex flex-col items-start justify-between gap-7 rounded-3xl bg-blue-600 p-8 text-white md:flex-row md:items-center md:p-12">
            <div>
              <div className="flex items-center gap-2 text-blue-100">
                <Sparkles size={19} />

                <span className="text-sm font-semibold uppercase tracking-wider">
                  Powered by Agentic AI
                </span>
              </div>

              <h2 className="mt-4 text-3xl font-extrabold md:text-4xl">
                Need help finding the right product?
              </h2>

              <p className="mt-3 max-w-xl text-blue-100">
                Your personal shopping assistant will help you explore,
                compare and discover products.
              </p>
            </div>

            {/* Open AI Chat */}
            <button
              onClick={openChat}
              className="shrink-0 rounded-xl bg-white px-7 py-4 font-bold text-blue-700 transition hover:bg-blue-50"
            >
              <span className="flex items-center gap-2">
                <Sparkles size={18} />
                Chat with AI
              </span>
            </button>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
