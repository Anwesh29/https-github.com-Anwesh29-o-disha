"""Celery worker entry point

Run with: celery -A worker worker --loglevel=info
Or for development: celery -A worker worker --loglevel=debug --pool=solo
"""
from celery_app import celery_app
# Import all tasks to ensure they're registered
from tasks import *


if __name__ == '__main__':
    celery_app.start()

