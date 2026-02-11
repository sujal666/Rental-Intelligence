import type { ListingRequest } from "./api";

export type ListingFormState = {
  city: string;
  locality: string;
  furnishing: string;
  house_type: string;
  area: string;
  beds: string;
  bathrooms: string;
  balconies: string;
  area_rate: string;
};

export const CITY_OPTIONS = ["Mumbai", "Pune", "Nagpur", "Bangalore", "New Delhi"] as const;
export const FURNISHING_OPTIONS = ["Unfurnished", "Semi-Furnished", "Furnished"] as const;

export function defaultListingForm(): ListingFormState {
  return {
    city: "Mumbai",
    locality: "",
    furnishing: "Semi-Furnished",
    house_type: "2 BHK Flat",
    area: "650",
    beds: "2",
    bathrooms: "2",
    balconies: "1",
    area_rate: "",
  };
}

function parsePositiveNumber(value: string, label: string): number {
  const v = Number(value);
  if (!Number.isFinite(v) || v <= 0) throw new Error(`${label} must be a positive number`);
  return v;
}

function parseNonNegativeInt(value: string, label: string): number {
  const v = Number(value);
  if (!Number.isFinite(v) || v < 0 || !Number.isInteger(v)) throw new Error(`${label} must be a non-negative integer`);
  return v;
}

export function toListingRequest(state: ListingFormState): ListingRequest {
  const city = state.city.trim();
  const locality = state.locality.trim();
  const furnishing = state.furnishing.trim();
  const house_type = state.house_type.trim();

  if (!city) throw new Error("City is required");
  if (!locality) throw new Error("Locality is required");
  if (!furnishing) throw new Error("Furnishing is required");
  if (!house_type) throw new Error("House type is required");

  const area = parsePositiveNumber(state.area, "Area");
  const beds = parseNonNegativeInt(state.beds, "Beds");
  const bathrooms = parseNonNegativeInt(state.bathrooms, "Bathrooms");
  const balconies = parseNonNegativeInt(state.balconies, "Balconies");

  const payload: ListingRequest = {
    city,
    locality,
    furnishing,
    house_type,
    area,
    beds,
    bathrooms,
    balconies,
  };

  const ar = state.area_rate.trim();
  if (ar) {
    payload.area_rate = parsePositiveNumber(ar, "Area rate");
  }

  return payload;
}

