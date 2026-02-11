export type ListingRequest = {
  house_type: string;
  locality: string;
  city: string;
  area: number;
  beds: number;
  bathrooms: number;
  balconies: number;
  furnishing: string;
  area_rate?: number;
};

export type PredictResponse = {
  predicted_rent: number;
  lower_rent: number;
  upper_rent: number;
};

export type PricingStatusRequest = ListingRequest & { actual_rent: number };
export type PricingStatusResponse = {
  predicted_rent: number;
  actual_rent: number;
  status: "Underpriced" | "Fair" | "Overpriced";
  deviation_percent: number;
};

export type InsightDoc = {
  id?: string;
  type?: string;
  city?: string;
  locality?: string;
  text?: string;
  stats?: Record<string, unknown>;
};

export type InsightsResponse =
  | { overview: InsightDoc | null; cities: InsightDoc[] }
  | { city: string; city_doc: InsightDoc | null; localities: InsightDoc[] };

export type ChatSource = {
  id?: string | null;
  type?: string | null;
  city?: string | null;
  locality?: string | null;
  score: number;
  text: string;
};

export type ChatResponse = {
  query: string;
  answer: string;
  llm_used: boolean;
  sources: ChatSource[];
};

function apiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL?.trim() || "http://localhost:3000";
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${apiBaseUrl()}${path}`;
  const res = await fetch(url, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(text || `Request failed (${res.status})`);
  }
  return (await res.json()) as T;
}

export async function health(): Promise<unknown> {
  const url = `${apiBaseUrl()}/health`;
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error(`Health failed (${res.status})`);
  return res.json();
}

export async function predict(payload: ListingRequest): Promise<PredictResponse> {
  return requestJson<PredictResponse>("/predict", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function pricingStatus(payload: PricingStatusRequest): Promise<PricingStatusResponse> {
  return requestJson<PricingStatusResponse>("/pricing-status", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function insights(city?: string): Promise<InsightsResponse> {
  const qs = city ? `?city=${encodeURIComponent(city)}` : "";
  const url = `${apiBaseUrl()}/city-insights${qs}`;
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(text || `Insights failed (${res.status})`);
  }
  return (await res.json()) as InsightsResponse;
}

export async function chat(query: string): Promise<ChatResponse> {
  return requestJson<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify({ query }),
  });
}

