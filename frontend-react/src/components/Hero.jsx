import { ArrowRight, ShieldCheck, Sparkles, Truck } from "lucide-react";
import { Link } from "react-router-dom";

import { useAIChat } from "../context/AIChatContext";

export default function Hero() {
  const { openChat } = useAIChat();

  return (
    <section className="relative isolate overflow-hidden bg-slate-950 text-white">
      <div className="absolute -left-36 top-12 -z-10 h-96 w-96 rounded-full bg-blue-600/20 blur-3xl" />
      <div className="absolute -bottom-40 right-0 -z-10 h-96 w-96 rounded-full bg-indigo-500/20 blur-3xl" />

      <div className="mx-auto grid max-w-7xl items-center gap-12 px-5 py-14 md:grid-cols-[1fr_0.95fr] md:py-20 lg:gap-16">
        <div>
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-400/30 bg-blue-500/10 px-4 py-2 text-xs font-semibold uppercase tracking-wider text-blue-200">
            <Sparkles size={15} /> Shopping, made personal
          </div>

          <h1 className="mt-6 max-w-2xl text-5xl font-extrabold leading-[1.06] tracking-tight md:text-6xl lg:text-7xl">
            Find what fits.
            <span className="block text-blue-400">Shop with confidence.</span>
          </h1>

          <p className="mt-6 max-w-xl text-base leading-7 text-slate-300 md:text-lg">
            Explore useful finds across tech, fashion and home. Tell our AI
            what you need and get recommendations from the ShopPilot catalogue.
          </p>

          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              to="/products"
              className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3.5 font-semibold text-white transition hover:bg-blue-500"
            >
              Explore products <ArrowRight size={18} />
            </Link>
            <button
              type="button"
              onClick={openChat}
              className="inline-flex items-center gap-2 rounded-xl border border-slate-600 bg-white/5 px-6 py-3.5 font-semibold text-white transition hover:border-slate-400 hover:bg-white/10"
            >
              <Sparkles size={18} /> Ask the AI assistant
            </button>
          </div>

          <div className="mt-9 flex flex-wrap gap-x-7 gap-y-3 text-sm text-slate-300">
            <span className="flex items-center gap-2">
              <Truck size={17} className="text-blue-400" /> Easy order tracking
            </span>
            <span className="flex items-center gap-2">
              <ShieldCheck size={17} className="text-blue-400" /> Secure account checkout
            </span>
          </div>
        </div>

        <div className="relative mx-auto w-full max-w-xl">
          <div className="absolute -inset-5 rounded-[2rem] bg-blue-500/15 blur-2xl" />
          <div className="relative overflow-hidden rounded-[1.75rem] border border-white/15 bg-white/5 p-3 shadow-2xl backdrop-blur">
            <img
              src="/images/electronics-editorial.png"
              alt="A curated assortment of electronics from the ShopPilot catalogue"
              className="aspect-[5/4] w-full rounded-[1.25rem] object-cover"
            />
            <div className="absolute bottom-6 left-6 right-6 rounded-2xl border border-white/60 bg-white/95 p-4 text-slate-900 shadow-xl sm:bottom-8 sm:left-8 sm:right-8 sm:p-5">
              <div className="flex items-start gap-3">
                <span className="rounded-xl bg-blue-600 p-2.5 text-white">
                  <Sparkles size={19} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-semibold uppercase tracking-wider text-blue-700">
                    ShopPilot AI
                  </p>
                  <p className="mt-1 text-sm font-semibold leading-5 text-slate-900 sm:text-base">
                    “What are you shopping for today?”
                  </p>
                </div>
                <ArrowRight size={18} className="mt-1 shrink-0 text-slate-500" />
              </div>
            </div>
          </div>
          <p className="mt-3 text-center text-[11px] text-slate-400">
            Catalogue category artwork
          </p>
        </div>
      </div>
    </section>
  );
}
