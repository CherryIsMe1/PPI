# UrodzinkiApp – Kalendarz Urodzin i Organizator Wydarzeń

Aplikacja webowa w frameworku **Django** do zarządzania kalendarzem urodzin znajomych, planowania wydarzeń okolicznościowych, zbierania deklaracji uczestnictwa (RSVP), prowadzenia dyskusji w komentarzach, głosowania w ankietach oraz wysyłania przypomnień e-mail.

---

## Funkcjonalności aplikacji

1. **Konta użytkowników i uprawnienia:**
   - Rejestracja, logowanie, wylogowanie oraz edycja profilu użytkownika.
   - Pełna izolacja danych prywatnych (`@login_required`, filtrowanie po zalogowanym użytkowniku).
   - Spersonalizowany panel administracyjny Django w języku polskim.

2. **Zarządzanie znajomymi i kalendarz:**
   - Dodawanie, edycja, usuwanie oraz wyszukiwanie znajomych (CRUD).
   - Automatyczne obliczanie wieku, daty kolejnych urodzin (z obsługą 29 lutego) oraz liczby dni do urodzin.
   - Pulpit z powiadomieniami o dzisiejszych i nadchodzących urodzinach (7 oraz 30 dni).
   - Interaktywny kalendarz w układzie miesięcznym i rocznym.

3. **Moduł wydarzeń:**
   - Tworzenie, edycja, usuwanie i przeglądanie wydarzeń (urodziny, niespodzianki, zrzutki na prezent, wyjścia).
   - Filtrowanie wydarzeń (nadchodzące, przeszłe, własne, zapisane) oraz wyszukiwarka.

4. **Uczestnicy, komentarze i głosowanie:**
   - Deklaracje obecności (RSVP: *Będę obecny*, *Być może*, *Nie mogę*) z listą uczestników i licznikami.
   - Sekcja komentarzy pod wydarzeniami z kontrolą uprawnień do usuwania.
   - Ankiety tworzone przez organizatora z oddawaniem/zmianą głosu i wynikami procentowymi.

5. **Przypomnienia e-mail i funkcje dodatkowe:**
   - Konfiguracja przypomnień e-mail w profilu użytkownika (wyprzedzenie 1–30 dni, włączanie wydarzeń).
   - Natychmiastowa wysyłka testowa z poziomu strony oraz historia wysłanych powiadomień (`ReminderLog`).
   - Polecenie terminalowe `python manage.py send_reminders` do automatycznej wysyłki cyklicznej.
   - Eksport kalendarza urodzin i wydarzeń do pliku `.ics` (iCalendar).

---

## Technologie

- **Backend:** Python 3, Django 5
- **Baza danych:** SQLite (`db.sqlite3`)
- **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons, Django Template Language (DTL)
- **Testy:** `django.test.TestCase` (11 testów jednostkowych)

---

## Struktura projektu

```text
PPI/
├── config/                     # Konfiguracja główna projektu Django
│   ├── settings.py             # Ustawienia bazy, języka (pl), poczty i plików statycznych
│   ├── urls.py                 # Główny routing projektu
│   └── wsgi.py                 # Punkt wejścia WSGI (produkcja)
├── birthdays/                  # Główna aplikacja projektu
│   ├── management/commands/    # Polecenie manage.py send_reminders
│   ├── migrations/             # Migracje bazy danych
│   ├── templates/birthdays/    # Szablony HTML widoków aplikacji
│   ├── admin.py                # Konfiguracja panelu administratora
│   ├── forms.py                # Formularze Django i walidacja
│   ├── models.py               # Modele bazy danych
│   ├── tests.py                # Testy jednostkowe
│   ├── urls.py                 # Ścieżki URL aplikacji
│   ├── utils.py                # Wysyłka przypomnień e-mail i eksport .ics
│   └── views.py                # Kontrolery widoków
├── static/css/custom.css       # Dedykowany arkusz stylów
├── templates/                  # Szablon bazowy, pasek nawigacji, komunikaty, stopka
├── manage.py                   # Narzędzie zarządzania Django
├── requirements.txt            # Lista wymaganych pakietów
└── README.md                   # Dokumentacja projektu
```

---

## Instrukcja uruchomienia lokalnego

1. **Sklonuj repozytorium i wejdź do folderu projektu:**
   ```bash
   git clone https://github.com/CherryIsMe1/PPI.git
   cd PPI
   ```

2. **Utwórz i aktywuj środowisko wirtualne:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # Linux / macOS
   # venv\Scripts\activate         # Windows
   ```

3. **Zainstaluj zależności:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Wykonaj migracje bazy danych:**
   ```bash
   python manage.py migrate
   ```

5. **(Opcjonalnie) Utwórz konto administratora:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Uruchom serwer deweloperski:**
   ```bash
   python manage.py runserver
   ```
   Aplikacja będzie dostępna pod adresem: `http://127.0.0.1:8000/`

---

## Testy i polecenia dodatkowe

- **Uruchomienie testów jednostkowych:**
  ```bash
  python manage.py test
  ```

- **Wysyłka przypomnień e-mail z linii poleceń:**
  ```bash
  python manage.py send_reminders
  ```
  *(Domyślnie w trybie lokalnym wiadomości wypisywane są w konsoli dzięki `ConsoleEmailBackend`. Po ustawieniu zmiennych środowiskowych `EMAIL_HOST_USER` i `EMAIL_HOST_PASSWORD` aplikacja przełącza się automatycznie na wysyłkę SMTP.)*

---

## Podział pracy w zespole

| Członek zespołu | Nr albumu | Rola | Zakres odpowiedzialności |
| :--- | :---: | :--- | :--- |
| **Hubert Jakubowski** | 32037 | **Frontend** | Projekt graficzny, szablony HTML (DTL), responsywny układ Bootstrap 5, arkusz `custom.css`, widok kalendarza, kart wydarzeń, ankiet i profilu. |
| **Jan Zaborowski** | 31401 | **Backend** | Konfiguracja Django, projekt modeli i migracji, logika widoków, autoryzacja i izolacja danych, formularze, przypomnienia e-mail, eksport `.ics`, testy jednostkowe. |

---

## Realizacja etapów projektu

- **Etap 1 (15.10.2026):** Pomysł i analiza – opis aplikacji, funkcjonalności, podział pracy i szkic interfejsu.
- **Etap 2 (29.10.2026):** Django i baza danych – konfiguracja projektu, modele, migracje.
- **Etap 3 (12.11.2026):** Użytkownicy – rejestracja, logowanie, profil i uprawnienia.
- **Etap 4 (26.11.2026):** Wydarzenia – tworzenie, edycja, usuwanie i wyświetlanie wydarzeń.
- **Etap 5 (10.12.2026):** Uczestnicy, komentarze i głosowanie – RSVP, dyskusja oraz ankiety.
- **Etap 6 (14.01.2026):** Przypomnienia i rozszerzenia – przypomnienia mailowe, eksport `.ics`, dopracowanie wyglądu.
- **Etap 7 (28.01.2026):** Finalizacja – kompletna aplikacja, `README.md`, instrukcja uruchomienia i podział pracy.
