import { ArrowUpRight } from "lucide-react";
import { Link } from "react-router-dom";

import CategoryArtwork from "./CategoryArtwork";

const categories = [
  {
    name: "Electronics",
    description: "Devices for work and play",
    image: "/images/electronics-editorial.png",
  },
  {
    name: "Fashion",
    description: "Everyday looks and essentials",
    image: "/images/fashion-editorial.png",
  },
  {
    name: "Home & Living",
    description: "Thoughtful pieces for your space",
    image: "/images/home-living-editorial.png",
  },
  {
    name: "Accessories",
    description: "The details that make it yours",
    image: "/images/accessories-editorial.png",
  },
  {
    name: "Smart Watches",
    description: "Stay connected on the move",
    image: "/images/electronics-editorial.png",
  },
  {
    name: "Mobiles",
    description: "Find your next phone",
    image: "/images/electronics-editorial.png",
  },
  {
    name: "Gaming",
    description: "Gear up for your next session",
    image: "/images/gaming-editorial.png",
  },
];

export default function CategorySection() {
  return (
    <section className="mx-auto max-w-7xl px-5 py-16 md:py-20">
      <div className="mb-8 flex items-end justify-between gap-4">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-blue-600">
            Explore collections
          </p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-slate-900 md:text-4xl">
            Shop by category
          </h2>
          <p className="mt-2 text-slate-500">
            Find a better fit for work, home and everything in between.
          </p>
        </div>

        <Link
          to="/products"
          className="hidden shrink-0 items-center gap-1 text-sm font-semibold text-blue-700 hover:text-blue-900 sm:inline-flex"
        >
          Browse all <ArrowUpRight size={16} />
        </Link>
      </div>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
        {categories.map((category) => (
          <Link
            key={category.name}
            to={`/products?category=${encodeURIComponent(category.name)}`}
            className="group overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:border-blue-200 hover:shadow-lg"
          >
            <CategoryArtwork
              category={category.name}
              imageUrl={category.image}
              categoryArt
              alt={`${category.name} collection`}
              className="aspect-[4/3] transition duration-500 group-hover:scale-[1.02]"
            />
            <div className="flex items-start justify-between gap-2 p-4 sm:p-5">
              <div>
                <h3 className="font-bold text-slate-900 group-hover:text-blue-700">
                  {category.name}
                </h3>
                <p className="mt-1 text-xs leading-5 text-slate-500 sm:text-sm">
                  {category.description}
                </p>
              </div>
              <span className="mt-0.5 rounded-full bg-slate-100 p-2 text-slate-600 transition group-hover:bg-blue-600 group-hover:text-white">
                <ArrowUpRight size={16} />
              </span>
            </div>
          </Link>
        ))}
      </div>
    </section>
  );
}
