from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from birthdays.models import ReminderSettings
from birthdays.utils import send_user_reminder


class Command(BaseCommand):
    help = "Wysyła przypomnienia e-mail o nadchodzących urodzinach i wydarzeniach."

    def handle(self, *args, **options):
        sent_count = 0
        skipped_count = 0

        for user in User.objects.filter(is_active=True):
            settings_obj, _ = ReminderSettings.objects.get_or_create(user=user)
            if not settings_obj.email_enabled:
                skipped_count += 1
                continue

            ok, msg = send_user_reminder(
                user=user,
                days_before=settings_obj.days_before,
                include_events=settings_obj.include_events,
                force=False,
            )
            if ok:
                sent_count += 1
                self.stdout.write(self.style.SUCCESS(f"[{user.username}] {msg}"))
            else:
                skipped_count += 1
                self.stdout.write(f"[{user.username}] Pominięto: {msg}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Zakończono. Wysłano: {sent_count}, pominięto: {skipped_count}."
            )
        )
