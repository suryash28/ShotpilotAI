
import { ShoppingBag, Mail, Sparkles } from "lucide-react";

export default function Footer() {
  return (
    <footer className="bg-slate-950 text-slate-300">
      <div className="mx-auto grid max-w-7xl gap-12 px-5 py-14 md:grid-cols-4">

        <div className="md:col-span-2">
          <div className="flex items-center gap-3 text-white">
            <ShoppingBag size={27} className="text-blue-400" />

            <span className="text-2xl font-extrabold">
              ShopPilot<span className="text-blue-400">-AI</span>
            </span>
          </div>

          <p className="mt-5 max-w-sm text-sm leading-7 text-slate-400">
            Discover a smarter way to shop. Find products, compare choices
            and enjoy a personalized shopping experience powered by AI.
          </p>

          <div className="mt-6 flex items-center gap-2 text-sm text-blue-400">
            <Sparkles size={18} />
            Smarter Shopping Starts Here
          </div>
        </div>

        <div>
          <h3 className="font-bold text-white">Quick Links</h3>

          <div className="mt-5 flex flex-col gap-3 text-sm">
            <a href="/" className="hover:text-blue-400">Home</a>
            <a href="/products" className="hover:text-blue-400">Products</a>
            <a href="/cart" className="hover:text-blue-400">Shopping Cart</a>
            <a href="/account" className="hover:text-blue-400">My Account</a>
          </div>
        </div>

        <div>
          <h3 className="font-bold text-white">Stay Connected</h3>

          <p className="mt-5 text-sm text-slate-400">
            Get updates about our latest shopping experience.
          </p>

          <div className="mt-4 flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-3">
            <Mail size={17} />
            <span className="text-sm text-slate-400">
              Your email address
            </span>
          </div>
        </div>

      </div>

      <div className="border-t border-slate-800 px-5 py-6 text-center text-xs text-slate-500">
        © {new Date().getFullYear()} ShopPilot-AI. All rights reserved.
      </div>
    </footer>
  );
}
