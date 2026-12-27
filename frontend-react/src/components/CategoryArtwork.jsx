import { useState } from "react";

const artFiles = {
  electronics: "/images/electronics-editorial.png",
  fashion: "/images/fashion-editorial.png",
  home: "/images/home-living-editorial.png",
  accessories: "/images/accessories-editorial.png",
  gaming: "/images/gaming-editorial.png",
};

export function getArtworkForCategory(category = "") {
  const value = String(category).toLowerCase();

  if (value.includes("fashion") || value.includes("apparel")) {
    return artFiles.fashion;
  }

  if (
    value.includes("home") ||
    value.includes("living") ||
    value.includes("appliance")
  ) {
    return artFiles.home;
  }

  if (value.includes("gaming")) {
    return artFiles.gaming;
  }

  if (value === "accessories" || value === "accessory") {
    return artFiles.accessories;
  }

  return artFiles.electronics;
}

export default function CategoryArtwork({
  category,
  imageUrl,
  alt,
  className = "",
  showLabel = false,
  categoryArt = false,
}) {
  const [failedUrl, setFailedUrl] = useState("");
  const canUseProductImage =
    !categoryArt && imageUrl && failedUrl !== imageUrl;
  const showingArtwork = categoryArt || !canUseProductImage;
  const src = categoryArt
    ? imageUrl || getArtworkForCategory(category)
    : canUseProductImage
      ? imageUrl
      : getArtworkForCategory(category);

  return (
    <div className={`relative overflow-hidden bg-slate-100 ${className}`}>
      <img
        src={src}
        alt={alt || `${category || "ShopPilot"} category illustration`}
        loading="lazy"
        onError={() => {
          if (canUseProductImage) setFailedUrl(imageUrl);
        }}
        className={`h-full w-full ${
          canUseProductImage ? "object-contain p-5" : "object-cover"
        }`}
      />
      {showLabel && showingArtwork && (
        <span className="absolute bottom-3 left-3 rounded-full bg-white/90 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide text-slate-600 shadow-sm">
          Category artwork
        </span>
      )}
    </div>
  );
}
