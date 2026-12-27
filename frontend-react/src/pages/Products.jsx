import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import ProductCard from "../components/ProductCard";
import { getProducts, getCategories } from "../services/api";

const PAGE_SIZE = 100;

const normalize = (value) =>
  String(value ?? "")
    .toLowerCase()
    .replace(/&/g, "and")
    .replace(/[^a-z0-9]+/g, "")
    .trim();

const aliases = {
  home: "homeandliving",
  homeliving: "homeandliving",
  smartwatch: "smartwatches",
  watches: "smartwatches",
  mobile: "mobiles",
  smartphone: "mobiles",
  smartphones: "mobiles",
};

const normalizeCategory = (value) => {
  const key = normalize(value);
  return aliases[key] || key;
};

const getList = (data, keys) => {
  if (Array.isArray(data)) return data;

  for (const key of keys) {
    if (Array.isArray(data?.[key])) return data[key];
  }

  return [];
};

export default function Products() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const selectedCategory = searchParams.get("category") || "all";
  const search = searchParams.get("search") || "";

  useEffect(() => {
    let active = true;

    const loadData = async () => {
      try {
        setLoading(true);
        setError("");

        const categoryResponse = await getCategories();

        const categoryList = getList(
          categoryResponse.data,
          ["categories", "items", "data"]
        );

        const allProducts = [];
        const seenIds = new Set();

        for (let page = 1; page <= 100; page++) {
          const response = await getProducts({
            page,
            limit: PAGE_SIZE,
          });

          const data = response.data;

          const items = getList(
            data,
            ["products", "items", "data"]
          );

          if (items.length === 0) break;

          let added = 0;

          for (const product of items) {
            if (!seenIds.has(product.id)) {
              seenIds.add(product.id);
              allProducts.push(product);
              added++;
            }
          }

          if (added === 0) break;

          const totalPages =
            data?.total_pages ?? data?.totalPages;

          if (totalPages && page >= totalPages) break;

          if (data?.total && allProducts.length >= data.total) {
            break;
          }

          if (items.length < PAGE_SIZE) break;
        }

        if (active) {
          setCategories(categoryList);
          setProducts(allProducts);
        }
      } catch (err) {
        console.error("Product loading failed:", err);

        if (active) {
          setError("Products load nahi ho paaye.");
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    loadData();

    return () => {
      active = false;
    };
  }, []);

  const categoryMap = useMemo(() => {
    return Object.fromEntries(
      categories.map((category) => [
        String(category.id),
        category.name,
      ])
    );
  }, [categories]);

  const filteredProducts = useMemo(() => {
    return products.filter((product) => {
      const productCategory =
        product.category?.name ||
        product.category_name ||
        categoryMap[String(product.category_id)] ||
        "";

      const selectedCategoryName =
        categoryMap[selectedCategory] || selectedCategory;
      const selectedCategoryKey = normalizeCategory(selectedCategoryName);
      const productCategoryKey = normalizeCategory(productCategory);
      const productText = `${product.name || ""} ${product.description || ""}`.toLowerCase();
      const isElectronicsGroup =
        selectedCategoryKey === "electronics" &&
        ![
          "fashion",
          "homeandliving",
          "accessories",
          "gaming",
          "gamingaccessories",
        ].includes(
          productCategoryKey
        );
      const isHomeGroup =
        selectedCategoryKey === "homeandliving" &&
        ["homeandliving", "homeappliances"].includes(productCategoryKey);
      const isAccessoriesGroup =
        selectedCategoryKey === "accessories" &&
        ["accessories", "computeraccessories"].includes(productCategoryKey);
      const isGamingGroup =
        selectedCategoryKey === "gaming" &&
        (productCategoryKey === "gaming" ||
          productCategoryKey === "gamingaccessories" ||
          (productCategoryKey === "laptops" &&
            /gaming|rtx|gtx|geforce|radeon rx|arc graphics/.test(productText)));

      const categoryMatch =
        selectedCategory === "all" ||
        productCategoryKey === selectedCategoryKey ||
        String(product.category_id) === selectedCategory ||
        isElectronicsGroup ||
        isHomeGroup ||
        isAccessoriesGroup ||
        isGamingGroup;

      const searchText = [
        product.name,
        product.title,
        product.description,
        product.brand,
        productCategory,
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();

      const searchMatch = searchText.includes(
        search.trim().toLowerCase()
      );

      return categoryMatch && searchMatch;
    });
  }, [products, selectedCategory, search, categoryMap]);

  const updateCategory = (category) => {
    const next = new URLSearchParams(searchParams);

    if (category === "all") {
      next.delete("category");
    } else {
      next.set("category", category);
    }

    setSearchParams(next);
  };

  return (
    <>
      <Navbar />

      <main className="mx-auto min-h-screen max-w-7xl px-5 py-10">
        <h1 className="text-3xl font-bold text-slate-900">
          Explore Products
        </h1>

        <p className="mt-2 text-slate-500">
          {loading
            ? "Loading products..."
            : `${filteredProducts.length} Products Found`}
        </p>

        {/* Category Filters */}
        <div className="my-7 flex flex-wrap gap-2">
          <button
            onClick={() => updateCategory("all")}
            className={`rounded-full px-5 py-2 text-sm font-semibold ${
              selectedCategory === "all"
                ? "bg-blue-600 text-white"
                : "bg-slate-100 text-slate-700"
            }`}
          >
            All Products
          </button>

          {categories.map((category) => (
            <button
              key={category.id}
              onClick={() => updateCategory(String(category.id))}
              className={`rounded-full px-5 py-2 text-sm font-semibold ${
                String(category.id) === selectedCategory ||
                normalizeCategory(category.name) ===
                  normalizeCategory(selectedCategory)
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-blue-50"
              }`}
            >
              {category.name}
            </button>
          ))}
        </div>

        {error && (
          <p className="py-10 text-center text-red-600">
            {error}
          </p>
        )}

        {!loading && !error && filteredProducts.length === 0 && (
          <p className="py-16 text-center text-slate-500">
            No products found in this category.
          </p>
        )}

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {filteredProducts.map((product) => (
            <ProductCard
              key={product.id}
              product={{
                ...product,
                category:
                  product.category?.name ||
                  product.category_name ||
                  categoryMap[String(product.category_id)] ||
                  "Electronics",
              }}
            />
          ))}
        </div>
      </main>

      <Footer />
    </>
  );
}

