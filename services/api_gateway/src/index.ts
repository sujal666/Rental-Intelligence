import axios from "axios";
import cors from "cors";
import "dotenv/config";
import express from "express";
import rateLimit from "express-rate-limit";
import helmet from "helmet";
import pinoHttp from "pino-http";
import { z } from "zod";

const envSchema = z.object({
  PORT: z.coerce.number().default(3000),
  PY_SERVICE_URL: z.string().url().default("http://localhost:8000"),
});

const env = envSchema.parse(process.env);

const app = express();
app.disable("x-powered-by");
app.use(helmet());
app.use(cors());
app.use(express.json({ limit: "1mb" }));
app.use(
  pinoHttp({
    redact: ["req.headers.authorization"],
  }),
);
app.use(
  rateLimit({
    windowMs: 60_000,
    limit: 120,
    standardHeaders: "draft-7",
    legacyHeaders: false,
  }),
);

const py = axios.create({
  baseURL: env.PY_SERVICE_URL,
  timeout: 60_000,
});

const asyncHandler =
  (fn: (req: express.Request, res: express.Response, next: express.NextFunction) => Promise<unknown>) =>
  (req: express.Request, res: express.Response, next: express.NextFunction) =>
    Promise.resolve(fn(req, res, next)).catch(next);

const listingSchema = z.object({
  house_type: z.string().min(1),
  locality: z.string().min(1),
  city: z.string().min(1),
  area: z.number().positive(),
  beds: z.number().int().nonnegative(),
  bathrooms: z.number().int().nonnegative(),
  balconies: z.number().int().nonnegative(),
  furnishing: z.string().min(1),
  area_rate: z.number().positive().optional(),
});

app.get(
  "/health",
  asyncHandler(async (_req, res) => {
    const r = await py.get(`/health`, { timeout: 5000 });
    res.json({ ok: true, ml_service: r.data });
  }),
);

app.post(
  "/predict",
  asyncHandler(async (req, res) => {
  const parsed = listingSchema.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: "invalid_request", details: parsed.error });

  const r = await py.post(`/predict`, parsed.data, { timeout: 30_000 });
  res.json(r.data);
}),
);

app.post(
  "/pricing-status",
  asyncHandler(async (req, res) => {
  const bodySchema = listingSchema.extend({ actual_rent: z.number().positive() });
  const parsed = bodySchema.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: "invalid_request", details: parsed.error });

  const r = await py.post(`/pricing-status`, parsed.data, { timeout: 30_000 });
  res.json(r.data);
}),
);

app.get(
  "/city-insights",
  asyncHandler(async (req, res) => {
  const city = typeof req.query.city === "string" ? req.query.city : undefined;
  const r = await py.get(`/insights`, { params: { city }, timeout: 30_000 });
  res.json(r.data);
}),
);

app.post(
  "/chat",
  asyncHandler(async (req, res) => {
  const parsed = z.object({ query: z.string().min(1) }).safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: "invalid_request", details: parsed.error });

  const r = await py.post(`/chat`, parsed.data, { timeout: 60_000 });
  res.json(r.data);
}),
);

app.use((_req, res) => {
  res.status(404).json({ error: "not_found" });
});

app.use((err: unknown, req: express.Request, res: express.Response, _next: express.NextFunction) => {
  req.log?.error({ err }, "request_failed");
  if (axios.isAxiosError(err)) {
    if (err.response) {
      return res.status(err.response.status).json(err.response.data);
    }
    return res.status(503).json({ error: "ml_service_unavailable" });
  }
  res.status(500).json({ error: "internal_error" });
});

app.listen(env.PORT, () => {
  console.log(`API gateway listening on :${env.PORT} (PY_SERVICE_URL=${env.PY_SERVICE_URL})`);
});
