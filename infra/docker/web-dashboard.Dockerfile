# --- Build Stage ---
FROM node:20-alpine AS builder

WORKDIR /app

COPY apps/web-dashboard/package.json apps/web-dashboard/package-lock.json ./
RUN npm ci

COPY apps/web-dashboard/ ./
RUN npm run build

# --- Runtime Stage ---
FROM nginx:1.25-alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY infra/docker/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
