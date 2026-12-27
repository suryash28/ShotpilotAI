import { useState } from "react";

const palettes = [
  { bg: "#eaf2ff", primary: "#2563eb", accent: "#93c5fd", dark: "#172554" },
  { bg: "#f1efff", primary: "#6d5ce8", accent: "#c4b5fd", dark: "#312e81" },
  { bg: "#e8f7f3", primary: "#0f8b78", accent: "#8ee0ce", dark: "#134e4a" },
  { bg: "#fff1e8", primary: "#e8793f", accent: "#fdba8c", dark: "#7c2d12" },
  { bg: "#fceef4", primary: "#cf4b83", accent: "#f9a8d4", dark: "#831843" },
  { bg: "#eef6e8", primary: "#5d8a3d", accent: "#b8d899", dark: "#365314" },
  { bg: "#e9f5fa", primary: "#2587a7", accent: "#9bd7e9", dark: "#164e63" },
  { bg: "#f9f2df", primary: "#b98727", accent: "#f1d58c", dark: "#713f12" },
  { bg: "#f0eef0", primary: "#605769", accent: "#b6adbd", dark: "#29232f" },
  { bg: "#eef1ec", primary: "#526e62", accent: "#abc2b5", dark: "#263c33" },
  { bg: "#edf0ff", primary: "#4657ba", accent: "#adb8fa", dark: "#242a67" },
  { bg: "#f8ece7", primary: "#a65f4d", accent: "#e5b6a9", dark: "#572d27" },
];

function hashText(value) {
  let hash = 2166136261;
  for (const character of String(value || "ShopPilot")) {
    hash ^= character.charCodeAt(0);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

function productImageKey(name) {
  return String(name || "product")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "") || "product";
}

function visualType(name = "", description = "") {
  // Classify from the item itself. A broad category such as "Home & Living"
  // must never turn a microwave into a shirt or a laptop into a plant.
  const text = `${name} ${description}`.toLowerCase();
  const matches = [
    [/microwave/, "microwave"],
    [/air fryer/, "airfryer"],
    [/refrigerator|\bfridge\b/, "fridge"],
    [/washing machine|\bwasher\b/, "washer"],
    [/vacuum/, "vacuum"],
    [/headset stand|laptop stand|cooling stand|laptop desk|desk|shoe rack|storage basket/, "furniture"],
    [/backpack|crossbody|tote|handbag|laptop sleeve|organizer pouch|wallet|card holder/, "bag"],
    [/gaming microphone|microphone|webcam/, "peripheral"],
    [/usb-c hub|adapter|flash drive|memory card|capture card|storage drive|hard drive|portable ssd|pen drive/, "storage"],
    [/router|ethernet gaming adapter|wifi adapter/, "router"],
    [/mouse pad|desk mat|bedsheet|towel|curtain|door mat|blanket|textile/, "textile"],
    [/tablet|ipad|\btab\b/, "tablet"],
    [/laptop|notebook/, "laptop"],
    [/smart ?phone|mobile phone|phone/, "phone"],
    [/headphone|earbud|earphone/, "headphones"],
    [/monitor|television|\btv\b/, "display"],
    [/smart ?watch|watch/, "watch"],
    [/camera|dslr/, "camera"],
    [/keyboard/, "keyboard"],
    [/\bmouse\b|\bmice\b/, "mouse"],
    [/purifier|milk frother|appliance/, "appliance"],
    [/shirt|t-shirt|t ?shirt|polo|tee/, "shirt"],
    [/trouser|pants|jeans|leggings/, "pants"],
    [/dress|kurta|cardigan|jacket|sweatshirt/, "dress"],
    [/sneaker|shoe|footwear/, "shoe"],
    [/sunglasses|eyewear|\bglasses\b/, "glasses"],
    [/pendant|necklace|earrings|jewelry/, "jewelry"],
    [/belt/, "belt"],
    [/scarf/, "scarf"],
    [/umbrella/, "umbrella"],
    [/baseball cap|\bcap\b/, "cap"],
    [/lamp|light|lighting/, "lamp"],
    [/planter|plant|vase/, "plant"],
    [/cushion|pillow/, "cushion"],
    [/cookware|plate|jar|bottle|tray|container|pan|pot|kettle/, "cookware"],
    [/bedsheet|towel|curtain|door mat|mouse pad|desk mat|blanket|textile/, "textile"],
    [/clock/, "clock"],
    [/controller|gamepad|console/, "controller"],
    [/speaker|soundbar/, "speaker"],
  ];

  for (const [pattern, type] of matches) {
    if (pattern.test(text)) return type;
  }
  return "device";
}

function ProductShape({ type, palette, variation }) {
  const { primary, accent, dark } = palette;
  const stroke = { stroke: dark, strokeWidth: 5, strokeLinecap: "round", strokeLinejoin: "round" };

  switch (type) {
    case "laptop":
      return <g {...stroke}><rect x="116" y="72" width="248" height="172" rx="17" fill={dark} /><rect x="128" y="84" width="224" height="148" rx="9" fill={primary} /><path d="M136 202c48-46 90-44 128-75 36 32 57 32 81 56v43H136z" fill={accent} stroke="none" /><path d="M77 258h326l-28 34H105z" fill={primary} /><path d="M65 258h350" /></g>;
    case "phone":
      return <g {...stroke}><rect x="169" y="48" width="142" height="270" rx="28" fill={dark} /><rect x="180" y="60" width="120" height="246" rx="20" fill={primary} /><path d="M188 253c40-61 77-12 104-98v140H188z" fill={accent} stroke="none" /><circle cx="204" cy="86" r="7" fill={accent} stroke="none" /><circle cx="226" cy="86" r="7" fill={accent} stroke="none" /></g>;
    case "headphones":
      return <g {...stroke}><path d="M115 213v-42a125 125 0 0 1 250 0v42" fill="none" strokeWidth="22" /><rect x="90" y="193" width="72" height="125" rx="26" fill={primary} /><rect x="318" y="193" width="72" height="125" rx="26" fill={primary} /><rect x="108" y="214" width="38" height="85" rx="15" fill={accent} stroke="none" /><rect x="334" y="214" width="38" height="85" rx="15" fill={accent} stroke="none" /></g>;
    case "display":
      return <g {...stroke}><rect x="83" y="62" width="314" height="203" rx="18" fill={dark} /><rect x="97" y="76" width="286" height="174" rx="9" fill={primary} /><path d="M108 222c60-53 115-27 166-101 42 49 65 52 98 39v90H108z" fill={accent} stroke="none" /><path d="M240 266v35m-60 0h120" /></g>;
    case "tablet":
      return <g {...stroke}><rect x="110" y="46" width="260" height="308" rx="24" fill={dark} /><rect x="122" y="59" width="236" height="279" rx="15" fill={primary} /><path d="M136 289c47-68 99-25 140-112 24 39 53 51 68 46v101H136z" fill={accent} stroke="none" /><circle cx="240" cy="322" r="7" fill={dark} stroke="none" /></g>;
    case "watch":
      return <g {...stroke}><path d="M191 48h98l24 70v164l-24 70h-98l-24-70V118z" fill={primary} /><rect x="149" y="104" width="182" height="192" rx="46" fill={dark} /><rect x="161" y="116" width="158" height="168" rx="37" fill={accent} /><circle cx="240" cy="200" r="49" fill={primary} stroke="none" /><path d="M240 167v35l28 18" fill="none" stroke={dark} strokeWidth="8" /></g>;
    case "camera":
      return <g {...stroke}><path d="M90 123h76l24-40h102l24 40h76v184H90z" fill={primary} /><circle cx="240" cy="216" r="73" fill={dark} /><circle cx="240" cy="216" r="51" fill={accent} /><circle cx="240" cy="216" r="28" fill={primary} /><circle cx="337" cy="155" r="10" fill={accent} /></g>;
    case "keyboard":
      return <g {...stroke}><rect x="75" y="121" width="330" height="161" rx="22" fill={dark} /><rect x="90" y="136" width="300" height="131" rx="13" fill={primary} />{Array.from({ length: 30 }, (_, i) => <rect key={i} x={105 + (i % 10) * 28} y={151 + Math.floor(i / 10) * 32} width="19" height="19" rx="5" fill={i % 3 === variation % 3 ? accent : "#ffffff"} opacity=".9" stroke="none" />)}<rect x="172" y="245" width="136" height="11" rx="5" fill={accent} stroke="none" /></g>;
    case "mouse":
      return <g {...stroke}><path d="M240 74c74 0 111 55 111 127v38c0 66-45 107-111 107s-111-41-111-107v-38c0-72 37-127 111-127z" fill={primary} /><path d="M240 82v91" /><path d="M240 173h-109" stroke={accent} strokeWidth="8" /><rect x="224" y="100" width="32" height="44" rx="13" fill={accent} stroke="none" /></g>;
    case "shirt":
      return <g {...stroke}><path d="m174 82 66 37 66-37 77 44-43 63-38-19v151H160V170l-38 19-43-63z" fill={primary} /><path d="m201 98 39 44 39-44" fill="none" stroke={accent} strokeWidth="12" /><path d="M240 142v96" stroke={accent} strokeWidth="7" /></g>;
    case "pants":
      return <g {...stroke}><path d="M146 72h188l-8 95 30 153H252l-18-137-18 137H124l30-153z" fill={primary} /><path d="M146 112h188m-94 0v71" fill="none" stroke={accent} strokeWidth="9" /></g>;
    case "shoe":
      return <g {...stroke}><path d="M86 236c59 3 96-23 120-80l53 28c27 46 58 60 106 67 28 4 44 29 40 58H92c-22-20-24-48-6-73z" fill={primary} /><path d="M94 275h292M205 189l-38 43m76-26-33 35m77-22-29 29" fill="none" stroke={accent} strokeWidth="10" /></g>;
    case "bag":
      return <g {...stroke}><path d="M114 142h252l20 185H94z" fill={primary} /><path d="M172 147v-26a68 68 0 0 1 136 0v26" fill="none" strokeWidth="16" /><rect x="136" y="183" width="208" height="83" rx="13" fill={accent} stroke="none" /><path d="M240 189v70" stroke={dark} strokeWidth="7" /></g>;
    case "furniture":
      return <g {...stroke}><path d="M80 149h320v46H80z" fill={primary} /><path d="M113 195v142m254-142v142" strokeWidth="19" /><path d="M140 149v-46a32 32 0 0 1 64 0v46m72 0v-46a32 32 0 0 1 64 0v46" fill={accent} /><path d="M96 222h288" stroke={accent} strokeWidth="8" /></g>;
    case "peripheral":
      return <g {...stroke}><rect x="126" y="74" width="228" height="256" rx="32" fill={primary} /><rect x="148" y="101" width="184" height="141" rx="20" fill={dark} /><circle cx="240" cy="171" r="49" fill={accent} /><circle cx="240" cy="171" r="27" fill={primary} /><path d="M175 277h130m-104 28h78" stroke={accent} strokeWidth="10" /></g>;
    case "appliance":
      return <g {...stroke}><rect x="132" y="49" width="216" height="307" rx="32" fill={primary} /><rect x="151" y="72" width="178" height="159" rx="18" fill={accent} /><rect x="160" y="244" width="160" height="92" rx="14" fill={dark} /><circle cx="196" cy="288" r="17" fill={accent} stroke="none" /><circle cx="240" cy="288" r="17" fill={accent} stroke="none" /><circle cx="284" cy="288" r="17" fill={accent} stroke="none" /></g>;
    case "microwave":
      return <g {...stroke}><rect x="78" y="110" width="324" height="190" rx="22" fill={primary} /><rect x="98" y="132" width="216" height="146" rx="12" fill={dark} /><rect x="110" y="143" width="192" height="124" rx="8" fill={accent} /><path d="M118 253c35-30 73-30 106 0v14H118z" fill={primary} stroke="none" /><circle cx="356" cy="154" r="11" fill={accent} /><circle cx="356" cy="194" r="11" fill={accent} /><circle cx="356" cy="234" r="11" fill={accent} /><path d="M125 318h230" /></g>;
    case "airfryer":
      return <g {...stroke}><rect x="144" y="58" width="192" height="294" rx="36" fill={primary} /><rect x="166" y="91" width="148" height="118" rx="20" fill={dark} /><rect x="177" y="102" width="126" height="95" rx="14" fill={accent} /><path d="M166 235h148v79q0 18-18 18h-112q-18 0-18-18z" fill={dark} /><circle cx="200" cy="275" r="10" fill={accent} stroke="none" /><circle cx="240" cy="275" r="10" fill={accent} stroke="none" /><circle cx="280" cy="275" r="10" fill={accent} stroke="none" /></g>;
    case "fridge":
      return <g {...stroke}><rect x="147" y="45" width="186" height="312" rx="20" fill={primary} /><path d="M147 179h186" /><path d="M301 91v59m0 64v88" strokeWidth="10" /><rect x="160" y="58" width="160" height="108" rx="10" fill={accent} opacity=".38" stroke="none" /></g>;
    case "washer":
      return <g {...stroke}><rect x="139" y="48" width="202" height="307" rx="24" fill={primary} /><rect x="158" y="69" width="164" height="54" rx="10" fill={accent} /><circle cx="240" cy="237" r="83" fill={dark} /><circle cx="240" cy="237" r="64" fill={accent} /><path d="M198 240c10-34 68-42 86-4 15 31-23 54-50 44-21-7-37-18-36-40z" fill={primary} stroke="none" /></g>;
    case "vacuum":
      return <g {...stroke}><path d="M119 258h193l-28 54H149z" fill={primary} /><path d="m253 254 47-156q9-29 31-21 20 7 12 31l-46 150" fill={dark} /><path d="M302 102h75" /><circle cx="174" cy="329" r="17" fill={dark} /><circle cx="272" cy="329" r="17" fill={dark} /></g>;
    case "glasses":
      return <g {...stroke}><rect x="72" y="133" width="142" height="113" rx="42" fill={primary} /><rect x="266" y="133" width="142" height="113" rx="42" fill={primary} /><path d="M214 177c16-17 36-17 52 0M72 172l-34-14m370 14 34-14" fill="none" strokeWidth="12" /><path d="M96 161c24-16 61-18 92-5v68c-39 26-88-5-92-63zm194-5c31-13 68-11 92 5-4 58-53 89-92 63z" fill={accent} stroke="none" opacity=".8" /></g>;
    case "jewelry":
      return <g {...stroke}><path d="M129 80c-12 150 27 224 111 255 84-31 123-105 111-255" fill="none" stroke={accent} strokeWidth="10" /><path d="m240 254 44 43-44 43-44-43z" fill={primary} /><circle cx="240" cy="297" r="16" fill={accent} stroke="none" /></g>;
    case "belt":
      return <g {...stroke}><rect x="76" y="149" width="328" height="96" rx="42" fill={primary} /><rect x="197" y="126" width="86" height="142" rx="17" fill={accent} /><rect x="214" y="148" width="52" height="98" rx="10" fill={dark} /><path d="M108 171v50m39-50v50m39-50v50m145-50v50m39-50v50" stroke={dark} strokeWidth="6" /></g>;
    case "scarf":
      return <g {...stroke}><path d="M122 77h102v199l-57 73-54-40 40-51V77zm134 0h102v181l40 51-54 40-57-73V77z" fill={primary} /><path d="M122 121h102m32 0h102" stroke={accent} strokeWidth="16" /><path d="m167 312 27 25m101-25-27 25" stroke={accent} strokeWidth="8" /></g>;
    case "umbrella":
      return <g {...stroke}><path d="M68 192a172 172 0 0 1 344 0c-38-34-76-34-114 0-38-34-76-34-116 0-38-34-76-34-114 0z" fill={primary} /><path d="M240 192v119a42 42 0 0 0 84 0" fill="none" stroke={dark} strokeWidth="13" /><path d="M240 192v-90m-116 90 116-90 116 90" fill="none" stroke={accent} strokeWidth="6" /></g>;
    case "cap":
      return <g {...stroke}><path d="M102 244c4-98 63-159 138-159 85 0 135 63 138 146-79-26-195-23-276 13z" fill={primary} /><path d="M102 244c89-39 205-39 276-13 43 16 40 56 6 67-81-23-190-19-275 12-32-10-37-42-7-66z" fill={accent} /><path d="M229 88v77" stroke={dark} strokeWidth="8" /></g>;
    case "lamp":
      return <g {...stroke}><path d="m140 111 200 0-42 96H182z" fill={primary} /><path d="M240 207v93m-80 20h160" fill="none" strokeWidth="15" /><ellipse cx="240" cy="322" rx="94" ry="20" fill={accent} /></g>;
    case "plant":
      return <g {...stroke}><path d="M159 213h162l-17 121H176z" fill={primary} /><path d="M240 218V97m0 86c-69 2-83-49-82-88 57 0 82 24 82 88zm1-29c64-4 86-46 87-88-57 2-83 24-87 88zm-2-19c-42-51-79-47-107-28 23 43 62 53 107 28z" fill={accent} stroke={dark} strokeWidth="5" /></g>;
    case "cushion":
      return <g {...stroke}><rect x="103" y="85" width="274" height="242" rx="47" fill={primary} /><path d="M137 117c55 37 151 37 206 0v178c-55-37-151-37-206 0z" fill={accent} stroke="none" /><path d="M137 117c55 37 151 37 206 0m-206 178c55-37 151-37 206 0" fill="none" stroke={dark} strokeWidth="7" /></g>;
    case "cookware":
      return <g {...stroke}><path d="M106 146h226a22 22 0 0 1 22 22v112a84 84 0 0 1-84 84h-102a84 84 0 0 1-84-84V168a22 22 0 0 1 22-22z" fill={primary} /><path d="M354 177h64v47h-64" fill={accent} /><path d="M156 126a84 84 0 0 1 168 0" fill="none" stroke={dark} strokeWidth="13" /><path d="M164 222h151" stroke={accent} strokeWidth="9" /></g>;
    case "textile":
      return <g {...stroke}><path d="M100 120 148 78h209l44 47-47 43v146l-52 43H92l42-50V161z" fill={primary} /><path d="M148 78v216m209-169v169M140 190h215m-215 52h215" fill="none" stroke={accent} strokeWidth="9" /></g>;
    case "clock":
      return <g {...stroke}><circle cx="240" cy="200" r="144" fill={primary} /><circle cx="240" cy="200" r="119" fill={accent} /><circle cx="240" cy="200" r="8" fill={dark} stroke="none" /><path d="M240 200v-72m0 72 62 41" fill="none" stroke={dark} strokeWidth="12" /><path d="M240 94v15m0 182v15m106-106h-15m-182 0h-15" stroke={dark} strokeWidth="8" /></g>;
    case "dress":
      return <g {...stroke}><path d="m194 68 46 27 46-27 68 37-44 58-31-15 60 178H141l60-178-31 15-44-58z" fill={primary} /><path d="m194 68 46 56 46-56m-95 80 49 12 49-12" fill="none" stroke={accent} strokeWidth="11" /></g>;
    case "controller":
      return <g {...stroke}><path d="M125 142h230c46 0 75 39 82 91l12 81c6 40-40 59-66 29l-57-63H174l-57 63c-26 30-72 11-66-29l12-81c7-52 36-91 62-91z" fill={primary} /><path d="M145 207v64m-32-32h64" stroke={accent} strokeWidth="13" /><circle cx="324" cy="214" r="12" fill={accent} /><circle cx="355" cy="251" r="12" fill={accent} /><circle cx="293" cy="251" r="12" fill={accent} /></g>;
    case "speaker":
      return <g {...stroke}><rect x="145" y="56" width="190" height="293" rx="35" fill={dark} /><rect x="161" y="73" width="158" height="259" rx="25" fill={primary} /><circle cx="240" cy="160" r="51" fill={accent} /><circle cx="240" cy="160" r="27" fill={dark} /><circle cx="240" cy="267" r="38" fill={accent} /><circle cx="240" cy="267" r="17" fill={dark} /></g>;
    case "device":
    default:
      return <g {...stroke}><rect x="117" y="91" width="246" height="235" rx="30" fill={primary} /><rect x="136" y="111" width="208" height="146" rx="18" fill={dark} /><path d="M151 236c38-44 71-34 103-71 33 29 57 27 75 46v29H151z" fill={accent} stroke="none" /><circle cx="240" cy="289" r="14" fill={accent} stroke="none" /></g>;
  }
}

export default function ProductArtwork({
  product,
  category: categoryOverride,
  className = "",
  alt,
}) {
  const [failedUrl, setFailedUrl] = useState("");
  const category = categoryOverride || product?.category?.name || product?.category || "";
  const name = product?.name || product?.product_name || "ShopPilot product";
  const description = product?.description || "";
  const productId = product?.id || product?.product_id || name;
  const seed = hashText(`${productId}:${category}:${name}`);
  const palette = palettes[seed % palettes.length];
  const type = visualType(name, description);
  const imageUrl = `/product-images/product-${productImageKey(name)}.svg`;

  if (failedUrl !== imageUrl) {
    return (
      <div className={`relative overflow-hidden rounded-xl bg-slate-100 ${className}`}>
        <img
          src={imageUrl}
          alt={alt || name}
          loading="lazy"
          onError={() => setFailedUrl(imageUrl)}
          className="h-full w-full object-contain"
        />
      </div>
    );
  }

  return (
    <div
      role="img"
      aria-label={alt || `${name} product illustration`}
      className={`relative flex items-center justify-center overflow-hidden rounded-xl ${className}`}
      style={{ background: `linear-gradient(140deg, ${palette.bg}, #ffffff 70%)` }}
    >
      <div
        aria-hidden="true"
        className="absolute -right-10 -top-10 h-36 w-36 rounded-full opacity-60 blur-2xl"
        style={{ backgroundColor: palette.accent }}
      />
      <div
        aria-hidden="true"
        className="absolute -bottom-14 -left-10 h-40 w-40 rounded-full opacity-40 blur-2xl"
        style={{ backgroundColor: palette.primary }}
      />
      <svg viewBox="0 0 480 400" className="relative z-10 h-full w-full p-4" focusable="false">
        <ellipse cx="240" cy="340" rx="158" ry="20" fill={palette.dark} opacity=".12" />
        <g transform={`rotate(${(seed % 7) - 3} 240 200)`}>
          <ProductShape type={type} palette={palette} variation={seed} />
        </g>
      </svg>
      <span className="absolute bottom-2 left-2 rounded-full border border-white/70 bg-white/80 px-2 py-1 text-[9px] font-semibold uppercase tracking-[0.12em] text-slate-600 shadow-sm">
        Product illustration
      </span>
      <span className="absolute right-3 top-3 h-2 w-2 rounded-full" style={{ backgroundColor: palette.primary }} />
    </div>
  );
}
