"""Smoke test: the test harness itself (import, env, FastAPI app object)."""
import main


def test_app_imports_without_network_calls():
    """main.py must import cleanly with only fake env vars, no real network."""
    assert main.app is not None


def test_health_route_is_registered():
    """The /health route exists on the FastAPI app (no DB/Stripe call needed)."""
    paths = {route.path for route in main.app.routes}
    assert "/health" in paths
