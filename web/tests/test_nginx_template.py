"""Render the web proxy's nginx template (the same ${VAR} substitution
nginx's own docker-entrypoint applies) and verify that exactly the three
Stripe/browser-facing payment endpoints disable the admin login, and no
other location does.
"""
import pathlib
import re

TEMPLATE_PATH = pathlib.Path(__file__).resolve().parents[1] / "nginx.conf.template"

EXPECTED_AUTH_BASIC_OFF_LOCATIONS = {
    "= /api/payment/webhook",
    "= /api/payment/success",
    "= /api/payment/cancel",
}


def render(template_text: str, env: dict) -> str:
    """Minimal stand-in for nginx's own envsubst-based templating:
    replace every ${VAR} with env[VAR], leaving unknown vars untouched."""
    return re.sub(r"\$\{(\w+)\}", lambda m: env.get(m.group(1), m.group(0)), template_text)


def test_only_the_three_public_payment_paths_disable_auth_basic():
    rendered = render(TEMPLATE_PATH.read_text(), {"WEB_SERVICE_TOKEN": "test-token"})

    off_locations = set(
        re.findall(r"location\s*(=?\s*\S+)\s*\{[^}]*?auth_basic\s+off;", rendered, re.DOTALL)
    )

    assert off_locations == EXPECTED_AUTH_BASIC_OFF_LOCATIONS


def test_every_other_location_keeps_the_admin_login():
    rendered = render(TEMPLATE_PATH.read_text(), {"WEB_SERVICE_TOKEN": "test-token"})

    all_locations = re.findall(r"location\s*(=?\s*\S+)\s*\{", rendered)
    locations_without_login = set(
        re.findall(r"location\s*(=?\s*\S+)\s*\{[^}]*?auth_basic\s+off;", rendered, re.DOTALL)
    )

    assert len(all_locations) > len(locations_without_login)
    for location in all_locations:
        if location not in EXPECTED_AUTH_BASIC_OFF_LOCATIONS:
            assert location not in locations_without_login


def test_server_level_admin_login_is_still_declared():
    rendered = render(TEMPLATE_PATH.read_text(), {"WEB_SERVICE_TOKEN": "test-token"})
    assert "auth_basic_user_file /etc/nginx/.htpasswd;" in rendered
