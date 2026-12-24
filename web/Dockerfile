# ── Build ──────────────────────────────────────────────────────────────
FROM node:20-slim AS builder
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci
COPY . .
RUN npm run build

# ── Serve ──────────────────────────────────────────────────────────────
FROM nginx:alpine
RUN apk add --no-cache openssl
COPY --from=builder /app/dist /usr/share/nginx/html
# nginx's official entrypoint substitutes ${WEB_SERVICE_TOKEN} (and any
# other env var) into templates before starting, writing the result to
# /etc/nginx/conf.d/*.conf.
COPY nginx.conf.template /etc/nginx/templates/nginx.conf.template
# Generates /etc/nginx/.htpasswd (root:nginx, 0640) from
# ADMIN_USERNAME/ADMIN_PASSWORD before nginx starts; nginx's own
# entrypoint runs every executable script under /docker-entrypoint.d/.
COPY docker-entrypoint.d/10-generate-htpasswd.sh /docker-entrypoint.d/10-generate-htpasswd.sh
RUN chmod +x /docker-entrypoint.d/10-generate-htpasswd.sh
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
