"""Shared test fixtures: no real network call to OpenAI or Postgres."""
import os
import sys

os.environ.setdefault("TRUSTED_SERVICE_TOKENS", "test-bot-token,test-web-token,test-chat-token")
os.environ.setdefault("ADMIN_SERVICE_TOKEN", "test-admin-token")

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("OPENAI_API_KEY", "sk-test-not-a-real-key")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
