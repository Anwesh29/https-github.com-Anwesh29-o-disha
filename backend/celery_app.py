"""Celery application configuration"""
from celery import Celery
from celery.schedules import crontab
from config import settings


# Initialize Celery app
celery_app = Celery(
    'odisha',
    broker=settings.RABBITMQ_URL,
    backend=settings.REDIS_URL
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes max per task
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Configure Celery Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    # Content scraping every 6 hours
    'scrape-content-every-6-hours': {
        'task': 'tasks.scrape_content',
        'schedule': 21600.0,  # 6 hours in seconds
        'args': ('all',)
    },
    # GitHub stats update daily at 2 AM
    'update-github-stats-daily': {
        'task': 'tasks.update_all_github_stats',
        'schedule': crontab(hour=2, minute=0)
    },
    # Full GitHub sync weekly on Sunday at 3 AM
    'sync-all-github-weekly': {
        'task': 'tasks.sync_all_students_github',
        'schedule': crontab(day_of_week=0, hour=3, minute=0)
    },
    # Cache warming: student caches daily at 2 AM
    'warm-student-caches-daily': {
        'task': 'tasks.warm_student_caches',
        'schedule': crontab(hour=2, minute=0)
    },
    # Cache warming: university analytics daily at 3 AM
    'warm-university-analytics-daily': {
        'task': 'tasks.warm_university_analytics_cache',
        'schedule': crontab(hour=3, minute=0)
    },
    # Cache warming: job matches daily at 4 AM
    'warm-job-matches-daily': {
        'task': 'tasks.warm_job_matches_cache',
        'schedule': crontab(hour=4, minute=0)
    },
    # Content recommendation model update daily at 1 AM
    'update-content-recommendations-daily': {
        'task': 'tasks.update_content_recommendations',
        'schedule': crontab(hour=1, minute=0)
    },
}

# Auto-discover tasks
celery_app.autodiscover_tasks(['tasks'])

