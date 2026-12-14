from django.core.management.base import BaseCommand
from scraping.tasks import scrape_page, dispatch_scraping_batch
from scraping.models import MonitoredURL

class Command(BaseCommand):
    help = "Manually trigger scraping jobs."

    def add_arguments(self, parser):
        parser.add_argument("--url-id", type=int, help="ID of a specific MonitoredURL to scrape")
        parser.add_argument("--batch", action="store_true", help="Run the batch dispatcher for all due URLs")

    def handle(self, *args, **options):
        url_id = options.get("url_id")
        batch = options.get("batch")

        if url_id:
            self.stdout.write(f"Queuing scrape for URL ID {url_id}...")
            scrape_page.delay(url_id)
            self.stdout.write(self.style.SUCCESS("Task dispatched to worker."))
        elif batch:
            self.stdout.write("Running batch dispatcher...")
            count = dispatch_scraping_batch()
            self.stdout.write(self.style.SUCCESS(f"Dispatched {count} jobs."))
        else:
            self.stdout.write(self.style.WARNING("Please specify --url-id <id> or --batch"))
