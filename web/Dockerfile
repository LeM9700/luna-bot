# ── Build ──────────────────────────────────────────────────────────────
FROM node:20-slim AS builder
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci
COPY . .
RUN npm run build

# ── Serve ──────────────────────────────────────────────────────────────
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
# nginx's official entrypoint substitutes ${WEB_SERVICE_TOKEN} (and any
# other env var) into templates before starting, writing the result to
# /etc/nginx/conf.d/*.conf.
COPY nginx.conf.template /etc/nginx/templates/nginx.conf.template
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
