"""Tasks package for Celery background tasks"""
from tasks.crs_tasks import calculate_crs_task
from tasks.recommendation_tasks import train_model_task, generate_batch_recommendations_task
from tasks.matching_tasks import (
    calculate_job_matches_task,
    calculate_student_matches_task,
    update_application_match_scores_task
)
from tasks.notification_tasks import (
    send_email_task,
    send_bulk_emails_task,
    send_application_notification_task
)
from tasks.vector_tasks import (
    generate_student_embedding_task,
    generate_job_embedding_task,
    batch_index_all_students_task,
    batch_index_all_jobs_task
)
from tasks.content_tasks import (
    scrape_content_task,
    update_content_recommendations_task
)
from tasks.github_tasks import (
    sync_student_github_task,
    update_all_github_stats_task,
    sync_all_students_github_task
)
from tasks.cache_warming_tasks import (
    warm_student_caches_task,
    warm_university_analytics_cache_task,
    warm_job_matches_cache_task
)

__all__ = [
    "calculate_crs_task",
    "train_model_task",
    "generate_batch_recommendations_task",
    "calculate_job_matches_task",
    "calculate_student_matches_task",
    "update_application_match_scores_task",
    "send_email_task",
    "send_bulk_emails_task",
    "send_application_notification_task",
    "generate_student_embedding_task",
    "generate_job_embedding_task",
    "batch_index_all_students_task",
    "batch_index_all_jobs_task",
    "scrape_content_task",
    "update_content_recommendations_task",
    "sync_student_github_task",
    "update_all_github_stats_task",
    "sync_all_students_github_task",
    "warm_student_caches_task",
    "warm_university_analytics_cache_task",
    "warm_job_matches_cache_task"
]

