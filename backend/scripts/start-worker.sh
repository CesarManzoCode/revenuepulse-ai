#!/usr/bin/env sh
set -e

celery -A app.jobs.celery_app.celery_app worker --loglevel=INFO
