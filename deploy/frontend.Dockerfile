# Frontend Next.js cho Dokploy. Build context là thư mục gốc workspace.
FROM node:24-bookworm-slim AS base
RUN npm install -g pnpm@11.17.0
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1

FROM base AS build
# NEXT_PUBLIC_API_URL được đóng vào bundle lúc build: đổi domain API thì
# phải build lại.
ARG NEXT_PUBLIC_API_URL
ARG API_INTERNAL_URL=http://backend:3101/api/v1
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
ENV API_INTERNAL_URL=$API_INTERNAL_URL
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY frontend/package.json frontend/
RUN pnpm install --frozen-lockfile --filter frontend
COPY frontend/ frontend/
RUN pnpm --filter frontend build

FROM base AS runtime
ENV NODE_ENV=production
COPY --from=build /app /app
WORKDIR /app/frontend
EXPOSE 3100
CMD ["pnpm", "start"]
