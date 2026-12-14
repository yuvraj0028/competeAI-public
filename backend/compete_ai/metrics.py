from prometheus_client import Counter, Histogram, Gauge, Summary

# ---- Scraping Metrics ----
scrape_total = Counter(
    'competeai_scrapes_total',
    'Total scraping attempts',
    ['status', 'scraper_type']
)  # status: success, failed, blocked, timeout

scrape_duration = Histogram(
    'competeai_scrape_duration_seconds',
    'Latency of scraping operations',
    ['scraper_type'],
    buckets=[1, 2, 5, 10, 20, 30, 60, 120]
)

scrape_backlog = Gauge(
    'competeai_scrape_backlog',
    'Number of pending scrape tasks in the queue'
)

# ---- AI & Intelligence Metrics ----
ai_task_total = Counter(
    'competeai_ai_tasks_total',
    'Total AI classification or generation tasks',
    ['task_type', 'status']
) # task_type: signal_classification, battlecard_generation

ai_task_duration = Histogram(
    'competeai_ai_task_duration_seconds',
    'Latency of AI operations',
    ['task_type'],
    buckets=[5, 10, 30, 60, 120, 300]
)

# ---- Data Health Metrics ----
signal_count = Counter(
    'competeai_signals_generated_total',
    'Total number of intelligence signals generated',
    ['impact', 'signal_type']
)

dedup_hits = Counter(
    'competeai_dedup_hits_total',
    'Number of times a scrape was deduplicated (no change)',
    ['url_id']
)
