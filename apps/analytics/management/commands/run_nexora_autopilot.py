from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Run NEXORA autopilot routine (stats + fraud scoring + insights). Safe for cron/task scheduler.'

    def handle(self, *args, **options):
        call_command('aggregate_daily_stats')
        call_command('score_click_fraud')
        call_command('generate_daily_insights')
        self.stdout.write(self.style.SUCCESS('NEXORA autopilot completed.'))
