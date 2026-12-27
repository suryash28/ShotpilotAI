import { Link } from "react-router-dom";
import { ArrowUpRight, Star } from "lucide-react";

import CategoryArtwork from "./CategoryArtwork";

const formatPrice = (amount) =>
  `₹${Number(amount || 0).toLocaleString("en-IN", {
    maximumFractionDigits: 2,
  })}`;

export default function ProductCard({ product }) {
  const category = product.category?.name || product.category || "Electronics";
  const rating = Number(product.average_rating || 0);
  const reviews = Number(product.review_count || 0);
  const detailsUrl = `/products/${product.id}`;

  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white transition duration-300 hover:-translate-y-1 hover:border-blue-200 hover:shadow-xl">
      <Link
        to={detailsUrl}
        aria-label={`View ${product.name}`}
        className="relative block"
      >
        <CategoryArtwork
          category={category}
          imageUrl={product.image_url}
          alt={product.image_url ? product.name : `${category} category artwork`}
          showLabel={!product.image_url}
          className="h-56 w-full"
        />
        <span className="absolute right-3 top-3 rounded-full bg-white/90 p-2 text-slate-700 shadow-sm transition group-hover:bg-blue-600 group-hover:text-white">
          <ArrowUpRight size={18} />
        </span>
      </Link>

      <div className="flex flex-1 flex-col p-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-blue-700">
          {category}
        </p>

        <Link
          to={detailsUrl}
          className="mt-2 line-clamp-2 min-h-12 font-bold leading-6 text-slate-900 hover:text-blue-700"
        >
          {product.name}
        </Link>

        <p className="mt-2 line-clamp-2 min-h-10 text-sm leading-5 text-slate-500">
          {product.description || "Thoughtfully selected for everyday use."}
        </p>

        <div className="mt-3 flex items-center gap-1 text-sm">
          <Star size={15} className="fill-amber-400 text-amber-400" />
          <span className="font-semibold text-slate-700">
            {reviews > 0 ? rating.toFixed(1) : "New"}
          </span>
          <span className="text-slate-400">
            {reviews > 0 ? `(${reviews})` : " · No reviews yet"}
          </span>
        </div>

        <div className="mt-auto flex items-center justify-between gap-3 pt-5">
          <span className="text-xl font-extrabold text-slate-900">
            {formatPrice(product.price)}
          </span>
          <Link
            to={detailsUrl}
            className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-blue-700"
          >
            View details <ArrowUpRight size={15} />
          </Link>
        </div>
      </div>
    </article>
  );
}
