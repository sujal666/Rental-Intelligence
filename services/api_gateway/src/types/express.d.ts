import type { Logger } from "pino";
import "express-serve-static-core";

declare module "express-serve-static-core" {
  interface Request {
    log: Logger;
  }
}

