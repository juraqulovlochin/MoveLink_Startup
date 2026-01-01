from django.core.management.base import BaseCommand
from bot.bot import run_bot


class Command(BaseCommand):
    help = 'Telegram botni ishga tushirish'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🤖 Bot ishga tushirilmoqda...'))
        run_bot()