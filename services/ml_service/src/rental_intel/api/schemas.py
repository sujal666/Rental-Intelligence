from __future__ import annotations

from pydantic import BaseModel, Field


class ListingFeatures(BaseModel):
    house_type: str = Field(..., examples=["2 BHK Flat"])
    locality: str = Field(..., examples=["Powai"])
    city: str = Field(..., examples=["Mumbai"])
    area: float = Field(..., gt=0, examples=[650])
    beds: int = Field(..., ge=0, examples=[2])
    bathrooms: int = Field(..., ge=0, examples=[2])
    balconies: int = Field(..., ge=0, examples=[1])
    furnishing: str = Field(..., examples=["Semi-Furnished"])
    area_rate: float | None = Field(default=None, gt=0, examples=[90])


class PredictResponse(BaseModel):
    predicted_rent: float
    lower_rent: float
    upper_rent: float


class PricingStatusRequest(ListingFeatures):
    actual_rent: float = Field(..., gt=0)


class PricingStatusResponse(BaseModel):
    predicted_rent: float
    actual_rent: float
    status: str
    deviation_percent: float


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1)


class ChatSource(BaseModel):
    id: str | None = None
    type: str | None = None
    city: str | None = None
    locality: str | None = None
    score: float
    text: str


class ChatResponse(BaseModel):
    query: str
    answer: str
    llm_used: bool = False
    sources: list[ChatSource] = []

