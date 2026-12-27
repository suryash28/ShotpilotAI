
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ShoppingBag,
  Search,
  ShoppingCart,
  UserRound,
  Menu,
  X,
  Sparkles,
  LogOut,
} from "lucide-react";

import { useAIChat } from "../context/AIChatContext";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const [search, setSearch] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);

  const { user, logout } = useAuth();
  const { openChat } = useAIChat();

  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    setMenuOpen(false);
    navigate("/login");
  };

  // Open AI Assistant
  const handleOpenAI = () => {
    setMenuOpen(false);
    openChat();
  };

  const handleSearch = () => {
    if (!search.trim()) return;

    navigate(`/products?search=${encodeURIComponent(search.trim())}`);
    setMenuOpen(false);
  };

  return (
    <header className="sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto max-w-7xl px-5">

        <div className="flex h-20 items-center justify-between gap-5">

          {/* Logo */}
          <Link to="/" className="flex shrink-0 items-center gap-2">
            <div className="rounded-xl bg-blue-600 p-2 text-white">
              <ShoppingBag size={25} />
            </div>

            <span className="text-2xl font-extrabold tracking-tight text-slate-900">
              ShopPilot<span className="text-blue-600">-AI</span>
            </span>
          </Link>

          {/* Desktop Search */}
          <div className="hidden max-w-xl flex-1 md:flex">
            <div className="flex w-full items-center rounded-xl border border-slate-200 bg-slate-50 px-4 focus-within:border-blue-500">
              <Search size={19} className="text-slate-400" />

              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleSearch();
                }}
                placeholder="Search products, brands and categories..."
                className="w-full bg-transparent px-3 py-3 text-sm outline-none"
              />

              <button
                onClick={handleSearch}
                className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
              >
                Search
              </button>
            </div>
          </div>

          {/* Desktop Actions */}
          <div className="hidden items-center gap-5 md:flex">

            <Link
              to="/cart"
              className="flex items-center gap-2 text-sm font-medium text-slate-700 hover:text-blue-600"
            >
              <ShoppingCart size={21} />
              Cart
            </Link>

            {user ? (
              <>
                <Link
                  to="/account"
                  className="flex items-center gap-2 text-sm font-medium text-slate-700 hover:text-blue-600"
                >
                  <UserRound size={21} />
                  {user.name}
                </Link>

                <button
                  onClick={handleLogout}
                  className="flex items-center gap-2 rounded-xl bg-red-50 px-4 py-2.5 text-sm font-semibold text-red-600 hover:bg-red-100"
                >
                  <LogOut size={17} />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="text-sm font-semibold text-slate-700 hover:text-blue-600"
                >
                  Login
                </Link>

                <Link
                  to="/register"
                  className="rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
                >
                  Register
                </Link>
              </>
            )}

            {/* AI Assistant */}
            <button
              type="button"
              onClick={handleOpenAI}
              className="flex items-center gap-2 rounded-xl bg-blue-50 px-4 py-2.5 text-sm font-semibold text-blue-700 transition hover:bg-blue-100"
            >
              <Sparkles size={17} />
              AI Assistant
            </button>

          </div>

          {/* Mobile Menu Button */}
          <button
            onClick={() => setMenuOpen(!menuOpen)}
            className="rounded-lg p-2 text-slate-700 md:hidden"
            aria-label="Toggle menu"
            aria-expanded={menuOpen}
          >
            {menuOpen ? <X /> : <Menu />}
          </button>

        </div>

        {/* Mobile Search */}
        <div className="pb-3 md:hidden">
          <div className="flex items-center rounded-lg border border-slate-200 bg-slate-50 px-3">
            <Search size={18} className="text-slate-400" />

            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") handleSearch();
              }}
              placeholder="Search products..."
              className="w-full bg-transparent p-3 text-sm outline-none"
            />

            <button
              onClick={handleSearch}
              className="text-sm font-semibold text-blue-600"
            >
              Search
            </button>
          </div>
        </div>

        {/* Categories Navigation */}
        <nav className="hidden items-center gap-8 pb-4 text-sm font-medium text-slate-600 md:flex">
          <Link to="/" className="text-blue-600">Home</Link>
          <Link to="/products" className="hover:text-blue-600">All Products</Link>
          <Link to="/products?category=electronics" className="hover:text-blue-600">Electronics</Link>
          <Link to="/products?category=fashion" className="hover:text-blue-600">Fashion</Link>
          <Link to="/products?category=home" className="hover:text-blue-600">Home & Living</Link>
          <Link to="/products?category=accessories" className="hover:text-blue-600">Accessories</Link>
        </nav>

        {/* Mobile Menu */}
        {menuOpen && (
          <div className="flex flex-col gap-4 border-t border-slate-100 py-5 text-sm md:hidden">

            <Link to="/" onClick={() => setMenuOpen(false)}>
              Home
            </Link>

            <Link to="/products" onClick={() => setMenuOpen(false)}>
              All Products
            </Link>

            <Link to="/cart" onClick={() => setMenuOpen(false)}>
              Cart
            </Link>

            {user ? (
              <>
                <Link to="/account" onClick={() => setMenuOpen(false)}>
                  My Account ({user.name})
                </Link>

                <button
                  onClick={handleLogout}
                  className="flex items-center gap-2 text-left font-semibold text-red-600"
                >
                  <LogOut size={17} />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" onClick={() => setMenuOpen(false)}>
                  Login
                </Link>

                <Link to="/register" onClick={() => setMenuOpen(false)}>
                  Register
                </Link>
              </>
            )}

            {/* Mobile AI Assistant */}
            <button
              type="button"
              onClick={handleOpenAI}
              className="flex items-center gap-2 rounded-xl bg-blue-50 px-4 py-3 text-left font-semibold text-blue-700 hover:bg-blue-100"
            >
              <Sparkles size={18} />
              AI Shopping Assistant
            </button>

          </div>
        )}

      </div>
    </header>
  );
}
