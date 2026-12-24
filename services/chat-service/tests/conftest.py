"""Shared test fixtures: no real network call to OpenAI, Postgres or Stripe."""
import os
import sys

os.environ.setdefault("TRUSTED_SERVICE_TOKENS", "test-bot-token,test-web-token,test-chat-token")
os.environ.setdefault("CHAT_SERVICE_TOKEN", "test-chat-token")

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("OPENAI_API_KEY", "sk-test-not-a-real-key")
os.environ.setdefault("STRIPE_SECRET_KEY", "sk_test_not_a_real_key")
os.environ.setdefault("STRIPE_WEBHOOK_SECRET", "whsec_test_not_a_real_key")
os.environ.setdefault("STRIPE_PRICE_ID", "price_test_not_a_real_price")
os.environ.setdefault("MEMORY_SERVICE_URL", "http://memory-service-test:8002")
os.environ.setdefault("PERSONALITY_SERVICE_URL", "http://personality-service-test:8003")
os.environ.setdefault("PAYMENT_SERVICE_URL", "http://payment-service-test:8004")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
