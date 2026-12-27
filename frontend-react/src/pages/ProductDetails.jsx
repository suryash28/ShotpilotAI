
import { useEffect, useState } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import {
  Star,
  ArrowLeft,
  Package,
  ShoppingCart,
  Plus,
  Minus,
  CheckCircle,
} from "lucide-react";

import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

import {
  getProductById,
  getProductVariants,
  getCarts,
  getCartDetails,
  createCart,
  addToCart,
  updateCartItem,
  getCategories,
} from "../services/api";
import ProductArtwork from "../components/ProductArtwork";

import { useAuth } from "../context/AuthContext";

export default function ProductDetails() {
  const { productId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [product, setProduct] = useState(null);
  const [variants, setVariants] = useState([]);
  const [selectedVariant, setSelectedVariant] = useState(null);

  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [addingToCart, setAddingToCart] = useState(false);

  const [error, setError] = useState("");
  const [cartMessage, setCartMessage] = useState("");

  useEffect(() => {
    const fetchProductDetails = async () => {
      try {
        setLoading(true);
        setError("");
        setCartMessage("");
        const [productResponse, variantsResponse, categoriesResponse] =
          await Promise.all([
            getProductById(productId),
            getProductVariants(productId),
            getCategories(),
          ]);

        const categories = Array.isArray(categoriesResponse.data)
          ? categoriesResponse.data
          : [];
        const categoryName = categories.find(
          (category) =>
            Number(category.id) ===
            Number(productResponse.data.category_id)
        )?.name;

        setProduct({
          ...productResponse.data,
          category: categoryName || "Electronics",
        });

        const availableVariants = Array.isArray(
          variantsResponse.data
        )
          ? variantsResponse.data
          : [];

        setVariants(availableVariants);

        setSelectedVariant(
          availableVariants.length > 0
            ? availableVariants[0]
            : null
        );

        setQuantity(1);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            "Unable to load product details."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchProductDetails();
  }, [productId]);

  const handleQuantityChange = (change) => {
    setQuantity((previous) =>
      Math.max(1, Math.min(10, previous + change))
    );
  };

  const handleAddToCart = async () => {
    setCartMessage("");
    setError("");

    if (!user) {
      navigate("/login", {
        state: { from: `/products/${productId}` },
      });
      return;
    }

    if (!selectedVariant) {
      setError("No product variant is currently available.");
      return;
    }

    try {
      setAddingToCart(true);

      // Get customer's carts.
      const cartsResponse = await getCarts();

      const carts = Array.isArray(cartsResponse.data)
        ? cartsResponse.data
        : [];

      // Find active cart.
      let activeCart = carts.find(
        (cart) =>
          String(cart.status).toLowerCase() === "active"
      );

      // Create cart if it does not exist.
      if (!activeCart) {
        const cartResponse = await createCart(user.id);
        activeCart = cartResponse.data;
      }

      // Fetch existing cart details.
      const detailsResponse = await getCartDetails(
        activeCart.id
      );

      const existingItems = Array.isArray(
        detailsResponse.data.items
      )
        ? detailsResponse.data.items
        : [];

      // Check duplicate product variant.
      const existingItem = existingItems.find(
        (item) =>
          Number(item.product_variant_id) ===
          Number(selectedVariant.id)
      );

      if (existingItem) {
        await updateCartItem(
          existingItem.cart_item_id,
          existingItem.quantity + quantity
        );
        setCartMessage("Cart quantity updated successfully.");
      } else {
        await addToCart({
          cart_id: activeCart.id,
          product_variant_id: selectedVariant.id,
          quantity,
        });
        setCartMessage("Product added to your cart successfully!");
      }

      setQuantity(1);

    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to add this product to your cart. Please try again."
      );
    } finally {
      setAddingToCart(false);
    }
  };

  if (loading) {
    return (
      <>
        <Navbar />

        <div className="flex min-h-96 items-center justify-center">
          <p className="text-lg font-semibold text-slate-500">
            Loading product details...
          </p>
        </div>

        <Footer />
      </>
    );
  }

  if (error && !product) {
    return (
      <>
        <Navbar />

        <div className="flex min-h-96 flex-col items-center justify-center gap-4 px-5">
          <Package size={48} className="text-slate-400" />

          <h2 className="text-xl font-bold text-slate-800">
            {error || "Product not found"}
          </h2>

          <Link
            to="/products"
            className="rounded-lg bg-blue-600 px-5 py-3 font-semibold text-white hover:bg-blue-700"
          >
            Back to Products
          </Link>
        </div>

        <Footer />
      </>
    );
  }

  const price = Number(
    selectedVariant?.price ?? product?.price ?? 0
  );

  const rating = Number(product?.average_rating || 0);
  const reviews = Number(product?.review_count || 0);

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-slate-50 px-5 py-10">
        <div className="mx-auto max-w-7xl">

          <Link
            to="/products"
            className="mb-8 inline-flex items-center gap-2 font-semibold text-slate-600 transition hover:text-blue-600"
          >
            <ArrowLeft size={18} />
            Back to Products
          </Link>

          <div className="grid gap-10 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm md:grid-cols-2 md:p-10">

            {/* Product Image */}
            <ProductArtwork
              product={product}
              category={product.category}
              alt={`${product.name} product image`}
              className="min-h-80 rounded-2xl md:min-h-[450px]"
            />

            {/* Product Information */}
            <div className="flex flex-col justify-center">

              <p className="text-sm font-bold uppercase tracking-wider text-blue-600">
                {product.category || "ShopPilot Product"}
              </p>

              <h1 className="mt-3 text-3xl font-extrabold text-slate-900 md:text-4xl">
                {product.name}
              </h1>

              <div className="mt-5 flex items-center gap-2">
                <Star
                  size={19}
                  className="fill-amber-400 text-amber-400"
                />

                <span className="font-bold text-slate-800">
                  {rating.toFixed(1)}
                </span>

                <span className="text-sm text-slate-500">
                  ({reviews} reviews)
                </span>
              </div>

              {/* Price */}
              <div className="my-6 border-y border-slate-100 py-6">
                <p className="text-3xl font-extrabold text-slate-900">
                  ₹{price.toLocaleString("en-IN")}
                </p>
              </div>

              {/* Variant Selection */}
              {variants.length > 0 && (
                <div className="mb-6">
                  <h2 className="mb-3 text-sm font-bold text-slate-900">
                    Select Variant
                  </h2>

                  <div className="flex flex-wrap gap-3">
                    {variants.map((variant) => (
                      <button
                        key={variant.id}
                        type="button"
                        onClick={() => {
                          setSelectedVariant(variant);
                          setCartMessage("");
                          setError("");
                        }}
                        className={`rounded-xl border px-4 py-3 text-sm font-semibold transition ${
                          selectedVariant?.id === variant.id
                            ? "border-blue-600 bg-blue-50 text-blue-700"
                            : "border-slate-200 text-slate-700 hover:border-blue-400"
                        }`}
                      >
                        {variant.variant_name}
                      </button>
                    ))}
                  </div>

                  {selectedVariant && (
                    <p className="mt-3 text-xs text-slate-500">
                      SKU: {selectedVariant.sku}
                    </p>
                  )}
                </div>
              )}

              {/* Description */}
              <h2 className="text-lg font-bold text-slate-900">
                Product Description
              </h2>

              <p className="mt-3 leading-7 text-slate-600">
                {product.description ||
                  "No description available."}
              </p>

              {/* Quantity */}
              <div className="mt-7">
                <p className="mb-3 text-sm font-bold text-slate-900">
                  Quantity
                </p>

                <div className="inline-flex items-center rounded-xl border border-slate-200">
                  <button
                    type="button"
                    onClick={() => handleQuantityChange(-1)}
                    disabled={quantity <= 1}
                    className="p-3 text-slate-600 transition hover:text-blue-600 disabled:cursor-not-allowed disabled:opacity-40"
                    aria-label="Decrease quantity"
                  >
                    <Minus size={18} />
                  </button>

                  <span className="min-w-10 text-center font-bold text-slate-900">
                    {quantity}
                  </span>

                  <button
                    type="button"
                    onClick={() => handleQuantityChange(1)}
                    disabled={quantity >= 10}
                    className="p-3 text-slate-600 transition hover:text-blue-600 disabled:cursor-not-allowed disabled:opacity-40"
                    aria-label="Increase quantity"
                  >
                    <Plus size={18} />
                  </button>
                </div>
              </div>

              {/* Feedback */}
              {error && (
                <p className="mt-5 rounded-lg bg-red-50 p-3 text-sm font-medium text-red-600">
                  {error}
                </p>
              )}

              {cartMessage && (
                <div className="mt-5 flex items-start gap-2 rounded-lg bg-green-50 p-3 text-sm font-medium text-green-700">
                  <CheckCircle
                    size={18}
                    className="mt-0.5 shrink-0"
                  />
                  {cartMessage}
                </div>
              )}

              {/* Buttons */}
              <div className="mt-7 flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={handleAddToCart}
                  disabled={
                    addingToCart || variants.length === 0
                  }
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-6 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  <ShoppingCart size={18} />

                  {addingToCart
                    ? "Adding..."
                    : "Add to Cart"}
                </button>

                <Link
                  to="/products"
                  className="inline-flex items-center justify-center rounded-xl border border-slate-300 px-6 py-3 font-semibold text-slate-700 transition hover:bg-slate-100"
                >
                  Continue Shopping
                </Link>
              </div>

              {cartMessage && (
                <Link
                  to="/cart"
                  className="mt-4 inline-block text-sm font-bold text-blue-600 hover:underline"
                >
                  View Cart →
                </Link>
              )}

              <p className="mt-5 text-sm text-slate-400">
                Product ID: {product.id}
              </p>

            </div>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
