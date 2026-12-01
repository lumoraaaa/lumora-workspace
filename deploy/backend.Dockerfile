# Backend NestJS cho Dokploy. Build context là thư mục gốc workspace
# (cần pnpm-lock.yaml và pnpm-workspace.yaml ở gốc).
FROM node:24-bookworm-slim AS base
RUN apt-get update \
  && apt-get install -y --no-install-recommends openssl ca-certificates \
  && rm -rf /var/lib/apt/lists/*
RUN npm install -g pnpm@11.17.0
WORKDIR /app

FROM base AS build
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY backend/package.json backend/
RUN pnpm install --frozen-lockfile --filter backend
COPY backend/ backend/
# prisma.config.ts đòi DATABASE_URL ngay cả khi chỉ generate; giá trị này
# chỉ dùng lúc build, không kết nối tới đâu.
RUN DATABASE_URL=postgresql://build:build@localhost:5432/build \
  pnpm --filter backend build

FROM base AS runtime
ENV NODE_ENV=production
# Giữ nguyên node_modules (kể cả prisma CLI và tsx) để chạy migrate và seed
# trong container.
COPY --from=build /app /app
WORKDIR /app/backend
EXPOSE 3101
CMD ["sh", "-c", "pnpm exec prisma migrate deploy && exec node dist/main.js"]
