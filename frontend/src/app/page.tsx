"use client";
import { useEffect, useMemo, useState } from "react";

type Listing = {
  id: string;
  purpose: string;
  list_price: number;
  currency: string;
  posted_at: string;
  property: {
    id: string;
    type: string;
    area_sft: number;
    bedrooms: number;
    bathrooms: number;
    amenities: string[];
  };
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000/api/v1";

export default function Home() {
  const [bedrooms, setBedrooms] = useState<number | "">("");
  const [purpose, setPurpose] = useState<string>("");
  const [minPrice, setMinPrice] = useState<string>("");
  const [maxPrice, setMaxPrice] = useState<string>("");
  const [amenities, setAmenities] = useState<string>("");
  const [results, setResults] = useState<Listing[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const query = useMemo(() => {
    const qs = new URLSearchParams();
    if (purpose) qs.set("purpose", purpose);
    if (minPrice) qs.set("min_price", String(minPrice));
    if (maxPrice) qs.set("max_price", String(maxPrice));
    if (bedrooms !== "" && bedrooms !== undefined) qs.set("bedrooms", String(bedrooms));
    if (amenities) qs.set("amenities", amenities);
    return qs.toString();
  }, [purpose, minPrice, maxPrice, bedrooms, amenities]);

  async function fetchListings() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/listings/?${query}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: Listing[] = await res.json();
      setResults(data);
    } catch (e: any) {
      setError(e.message || "Failed to fetch");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchListings();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="min-h-screen bg-zinc-50 text-zinc-900">
      <div className="mx-auto max-w-5xl px-6 py-10">
        <h1 className="text-3xl font-semibold">FairRent AI – Bashundhara</h1>
        <p className="mt-2 text-zinc-600">Search listings and see fair-price estimates.</p>

        <div className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-6">
          <select
            className="rounded-md border px-3 py-2 md:col-span-1"
            value={purpose}
            onChange={(e) => setPurpose(e.target.value)}
          >
            <option value="">Purpose</option>
            <option value="rent">Rent</option>
            <option value="buy">Buy</option>
          </select>
          <input
            className="rounded-md border px-3 py-2 md:col-span-1"
            type="number"
            placeholder="Min price"
            value={minPrice}
            onChange={(e) => setMinPrice(e.target.value)}
          />
          <input
            className="rounded-md border px-3 py-2 md:col-span-1"
            type="number"
            placeholder="Max price"
            value={maxPrice}
            onChange={(e) => setMaxPrice(e.target.value)}
          />
          <input
            className="rounded-md border px-3 py-2 md:col-span-1"
            type="number"
            placeholder="Bedrooms"
            value={bedrooms}
            onChange={(e) => setBedrooms(e.target.value === "" ? "" : Number(e.target.value))}
            min={0}
          />
          <input
            className="rounded-md border px-3 py-2 md:col-span-2"
            type="text"
            placeholder="Amenities (comma-separated)"
            value={amenities}
            onChange={(e) => setAmenities(e.target.value)}
          />
          <div className="md:col-span-6 flex gap-2">
            <button
              onClick={fetchListings}
              className="rounded-md bg-black px-4 py-2 text-white hover:bg-zinc-800"
            >
              Search
            </button>
          </div>
        </div>

        {loading && <p className="mt-6">Loading…</p>}
        {error && <p className="mt-6 text-red-600">{error}</p>}

        <div className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-2">
          {results.map((l) => (
            <ListingCard key={l.id} item={l} />
          ))}
        </div>
      </div>
    </div>
  );
}

function ListingCard({ item }: { item: Listing }) {
  const [fair, setFair] = useState<{
    fair_price: number;
    pct_over_under: number;
    label: string;
    lower: number;
    upper: number;
  } | null>(null);

  useEffect(() => {
    async function run() {
      try {
        const res = await fetch(`${API_BASE}/valuation/property?listing_id=${item.id}`);
        if (!res.ok) return;
        const data = await res.json();
        setFair(data);
      } catch {}
    }
    run();
  }, [item.id]);

  return (
    <div className="rounded-lg border bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <div className="text-sm uppercase tracking-wide text-zinc-500">{item.property.type}</div>
        <div className="text-xs text-zinc-500">{new Date(item.posted_at).toLocaleDateString()}</div>
      </div>
      <div className="mt-2 text-lg font-semibold">{item.purpose.toUpperCase()} • {item.currency} {item.list_price.toLocaleString()}</div>
      <div className="mt-1 text-sm text-zinc-600">
        {item.property.bedrooms} bd • {item.property.bathrooms} ba • {item.property.area_sft} sft
      </div>
      <div className="mt-2 text-sm text-zinc-600">Amenities: {item.property.amenities.join(", ") || "—"}</div>
      {fair && (
        <div className="mt-3 rounded-md bg-zinc-50 p-3 text-sm">
          <div className="font-medium">
            Fair price: {item.currency} {fair.fair_price.toLocaleString()} ({fair.label})
          </div>
          <div className="text-zinc-600">
            {Math.round(fair.pct_over_under * 100)}% vs list • Band: {item.currency} {fair.lower.toLocaleString()} – {fair.upper.toLocaleString()}
          </div>
        </div>
      )}
    </div>
  );
}
