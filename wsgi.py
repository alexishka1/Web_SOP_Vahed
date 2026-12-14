"""WSGI entrypoint for production servers and Vercel Python runtime."""

from app import create_app

app = create_app()
