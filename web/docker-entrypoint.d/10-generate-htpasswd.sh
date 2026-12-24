#!/bin/sh
# Generate /etc/nginx/.htpasswd from ADMIN_USERNAME/ADMIN_PASSWORD before
# nginx starts, so the admin login enforced in nginx.conf.template has a
# credential file to check against. Runs as root (standard for
# /docker-entrypoint.d/ scripts), then hands a group-readable file to the
# nginx worker process (user "nginx", group "nginx").
set -eu

: "${ADMIN_USERNAME:?ADMIN_USERNAME must be set to enable the admin login}"
: "${ADMIN_PASSWORD:?ADMIN_PASSWORD must be set to enable the admin login}"

HTPASSWD_FILE=/etc/nginx/.htpasswd

HASH=$(printf '%s' "$ADMIN_PASSWORD" | openssl passwd -apr1 -stdin)
printf '%s:%s\n' "$ADMIN_USERNAME" "$HASH" > "$HTPASSWD_FILE"
chown root:nginx "$HTPASSWD_FILE"
chmod 0640 "$HTPASSWD_FILE"
