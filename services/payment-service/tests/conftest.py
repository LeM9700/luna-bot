"""Shared test fixtures: no real network call to Stripe or Postgres."""
import os
import sys

os.environ.setdefault("TRUSTED_SERVICE_TOKENS", "test-bot-token,test-web-token,test-chat-token")

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("STRIPE_SECRET_KEY", "sk_test_not_a_real_key")
os.environ.setdefault("STRIPE_WEBHOOK_SECRET", "whsec_test_not_a_real_key")
os.environ.setdefault("STRIPE_PRICE_ID", "price_test_not_a_real_price")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
