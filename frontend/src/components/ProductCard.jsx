import { Heart, ShoppingBag } from "lucide-react";
import { Link } from "react-router-dom";
import { useState } from "react";

import { useCart } from "../context/CartContext";

function formatPrice(value) {
  return `Rs. ${Number(value).toLocaleString("en-IN")}`;
}

export default function ProductCard({ product }) {
  const { addItem } = useCart();
  const [status, setStatus] = useState("");
  const primaryImage =
    product.images?.find((image) => image.is_primary) || product.images?.[0];
  const salePrice = product.sale_price || product.base_price;
  return (
    <article>
      <Link
        to={`/products/${product.id}`}
        className="group relative block overflow-hidden bg-[#d5c8b4]"
      >
        {primaryImage ? (
          <img
            src={primaryImage.image_url}
            alt={primaryImage.alt_text || product.name}
            loading="lazy"
            className="aspect-[0.78] w-full object-cover transition duration-700 group-hover:scale-105"
          />
        ) : (
          <div className="aspect-[0.78] bg-[#d5c8b4]" />
        )}
        <button
          type="button"
          className="absolute right-3 top-3 rounded-full bg-[#f6f2eb]/90 p-2"
          aria-label={`Save ${product.name}`}
          onClick={(event) => event.preventDefault()}
        >
          <Heart size={15} strokeWidth={1.5} />
        </button>
        {product.sale_price && (
          <span className="absolute bottom-3 left-3 bg-[#c96e4b] px-2 py-1 text-[10px] font-bold uppercase tracking-[0.15em] text-white">
            Sale
          </span>
        )}
      </Link>
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="mt-4 font-serif text-xl">{product.name}</h2>
          <p className="mt-1 text-xs uppercase tracking-[0.13em] text-[#6d7d75]">
            {product.brand}
          </p>
          <p className="mt-3 text-sm">
            {formatPrice(salePrice)}
            {product.sale_price && (
              <span className="ml-2 text-[#8b918b] line-through">
                {formatPrice(product.base_price)}
              </span>
            )}
          </p>
        </div>
        <button
          type="button"
          className="mt-4 border border-[#19332c] p-2"
          aria-label={`Quick add ${product.name}`}
          onClick={async () => {
            const variant = product.variants?.find((item) => item.is_active && item.stock_quantity > 0);
            if (!variant) return setStatus("Sold out");
            try { await addItem(variant.id); setStatus("Added"); } catch { setStatus("Unavailable"); }
          }}
        >
          <ShoppingBag size={15} strokeWidth={1.5} />
        </button>
      </div>
      {status && <p className="mt-2 text-xs text-[#c96e4b]">{status}</p>}
    </article>
  );
}
