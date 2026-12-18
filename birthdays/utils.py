from datetime import date, timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.db.models import Q
from django.utils import timezone
from .models import Friend, Event, ReminderSettings, ReminderLog


def build_reminder_message(user, days_before=7, include_events=True):
    """Buduje temat oraz treść maila z nadchodzącymi urodzinami i wydarzeniami."""
    all_friends = list(Friend.objects.filter(user=user))
    upcoming_friends = [
        f for f in all_friends if 0 <= f.days_until_birthday <= days_before
    ]
    upcoming_friends.sort(key=lambda f: f.days_until_birthday)

    upcoming_events = []
    if include_events:
        today = date.today()
        limit_date = today + timedelta(days=days_before)
        upcoming_events = list(
            Event.objects.filter(
                Q(user=user) | Q(participants__user=user, participants__status='going'),
                date__gte=today,
                date__lte=limit_date,
            )
            .distinct()
            .order_by('date', 'time')
        )

    if not upcoming_friends and not upcoming_events:
        return None, None

    lines = [
        f"Cześć {user.first_name or user.username}!",
        "",
        f"Oto Twoje przypomnienie z UrodzinkiApp na najbliższe {days_before} dni:",
        "",
    ]

    if upcoming_friends:
        lines.append("=== NADCHODZĄCE URODZINY ===")
        for f in upcoming_friends:
            if f.days_until_birthday == 0:
                when = "DZISIAJ"
            elif f.days_until_birthday == 1:
                when = "jutro"
            else:
                when = f"za {f.days_until_birthday} dni"
            lines.append(
                f"- {f.first_name} {f.last_name}: {f.next_birthday.strftime('%d.%m.%Y')} "
                f"({when}, kończy {f.upcoming_age} lat)"
            )
            if f.notes:
                lines.append(f"  Notatka: {f.notes}")
        lines.append("")

    if upcoming_events:
        lines.append("=== NADCHODZĄCE WYDARZENIA ===")
        for ev in upcoming_events:
            time_str = f" o {ev.time.strftime('%H:%M')}" if ev.time else ""
            loc_str = f" | Miejsce: {ev.location}" if ev.location else ""
            lines.append(
                f"- {ev.title} ({ev.date.strftime('%d.%m.%Y')}{time_str}{loc_str})"
            )
        lines.append("")

    lines.append("Pozdrawiamy,")
    lines.append("Zespół UrodzinkiApp")

    subject = f"UrodzinkiApp: Przypomnienie ({len(upcoming_friends)} ur., {len(upcoming_events)} wyd.)"
    body = "\n".join(lines)
    return subject, body


def send_user_reminder(user, days_before=7, include_events=True, force=False):
    """Wysyła przypomnienie e-mail do użytkownika i zapisuje wpis w ReminderLog."""
    if not user.email:
        return False, "Użytkownik nie ma przypisanego adresu e-mail."

    subject, body = build_reminder_message(
        user, days_before=days_before, include_events=include_events
    )

    if not subject:
        if not force:
            return False, "Brak nadchodzących urodzin i wydarzeń w wybranym zakresie."
        subject = "UrodzinkiApp: Testowe przypomnienie e-mail"
        body = (
            f"Cześć {user.first_name or user.username}!\n\n"
            f"Twoje przypomnienia e-mail działają poprawnie.\n"
            f"W ciągu najbliższych {days_before} dni nie masz jeszcze zapisanych urodzin ani wydarzeń.\n\n"
            f"Pozdrawiamy,\nZespół UrodzinkiApp"
        )

    send_mail(
        subject=subject,
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

    ReminderLog.objects.create(
        user=user,
        recipient_email=user.email,
        subject=subject,
        body=body,
    )

    reminder_settings, _ = ReminderSettings.objects.get_or_create(user=user)
    reminder_settings.last_sent_at = timezone.now()
    reminder_settings.save(update_fields=['last_sent_at'])

    return True, f"Wysłano przypomnienie na adres {user.email}."


def _escape_ics(value):
    """Escapuje znaki specjalne zgodnie ze standardem RFC 5545 (iCalendar)."""
    if not value:
        return ""
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def generate_ics_calendar(friends, events):
    """Generuje zawartość pliku .ics (iCalendar) dla urodzin znajomych i wydarzeń."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//UrodzinkiApp//Kalendarz Urodzin i Wydarzen//PL",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]

    for f in friends:
        bday = f.next_birthday
        dt_start = bday.strftime("%Y%m%d")
        dt_end = (bday + timedelta(days=1)).strftime("%Y%m%d")
        summary = _escape_ics(f"Urodziny: {f.first_name} {f.last_name} ({f.upcoming_age} lat)")
        desc = _escape_ics(f.notes) if f.notes else "Urodziny znajomego z UrodzinkiApp"
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:friend-{f.pk}-{dt_start}@urodzinkiapp",
            f"DTSTART;VALUE=DATE:{dt_start}",
            f"DTEND;VALUE=DATE:{dt_end}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{desc}",
            "END:VEVENT",
        ])

    for ev in events:
        dt_start = ev.date.strftime("%Y%m%d")
        dt_end = (ev.date + timedelta(days=1)).strftime("%Y%m%d")
        summary = _escape_ics(ev.title)
        desc = _escape_ics(ev.description) if ev.description else _escape_ics(ev.get_event_type_display())
        loc = _escape_ics(ev.location)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:event-{ev.pk}-{dt_start}@urodzinkiapp",
            f"DTSTART;VALUE=DATE:{dt_start}",
            f"DTEND;VALUE=DATE:{dt_end}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{desc}",
        ])
        if loc:
            lines.append(f"LOCATION:{loc}")
        lines.append("END:VEVENT")

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
