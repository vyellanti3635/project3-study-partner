import express, { Application, Router } from 'express';
import helmet from 'helmet';
import mongoSanitize from 'express-mongo-sanitize';
import pinoHttp from 'pino-http';
import cors from 'cors';
import { env } from './config/env';
import { logger } from './lib/logger';
import { notFound } from './middleware/notFound';
import { errorHandler } from './middleware/errorHandler';

export function createApp(): Application {
  const app = express();

  // Trust the first proxy in production (Render load balancer)
  if (env.NODE_ENV === 'production') {
    app.set('trust proxy', 1);
  }

  // Security headers
  app.use(
    helmet({
      hsts:
        env.NODE_ENV === 'production'
          ? { maxAge: 15552000, includeSubDomains: true }
          : false,
    })
  );

  // Request logging
  app.use(
    pinoHttp({
      logger,
      redact: ['req.headers.authorization', 'req.headers.cookie'],
    })
  );

  // Body parsing
  app.use(express.json());
  app.use(express.urlencoded({ extended: false }));

  // Strip MongoDB query operators from user input
  app.use(mongoSanitize());

  // CORS in development only (Vite proxy handles same-origin in dev;
  // production is single-origin so no CORS needed)
  if (env.NODE_ENV === 'development') {
    app.use(
      cors({
        origin: env.CLIENT_ORIGIN ?? 'http://localhost:5173',
        credentials: true,
      })
    );
  }

  // Session middleware will be mounted here in task 2.2
  // (placeholder — the session middleware is added after the models exist)

  // API router placeholder — real routes mounted in later tasks
  const apiRouter = Router();
  app.use('/api', apiRouter);

  // 404 and central error handler (must be last)
  app.use(notFound);
  app.use(errorHandler);

  return app;
}
