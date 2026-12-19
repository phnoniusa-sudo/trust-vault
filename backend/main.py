"""FastAPI application entrypoint exposing the Trust Vault PolicyEngine, compliance status, and transparency endpoints."""
from backend.policy_engine import app

__all__ = ["app"]
