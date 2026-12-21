#!/bin/sh
set -eu
API_BASE="${API_BASE:-http://127.0.0.1:8000}"
js_escape() {
  printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'
}
{
  printf 'window.CLOUDPILOT_API = "%s";\n' "$(js_escape "$API_BASE")"
  if [ -n "${APP_API_KEY:-}" ]; then
    printf 'window.CLOUDPILOT_APP_API_KEY = "%s";\n' "$(js_escape "$APP_API_KEY")"
  fi
} > /usr/share/nginx/html/config.js
exec nginx -g "daemon off;"
