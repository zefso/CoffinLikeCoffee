# Horyzont — CoffinLikeCoffee

Aplikacja dla klientów i pracowników cmentarza, która ma ułatwiać wybór miejsca pochówku, rezerwację oraz zarządzanie dostępnością miejsc w jednym systemie.

## O projekcie

Horyzont to projekt systemu zarządzania wielopoziomowym cmentarzem. Klient przegląda mapę i rezerwuje miejsce zgodnie z wybranym pakietem. Zarządca obsługuje rezerwacje i aktualizuje dostępność, a administrator zarządza kontami i uprawnieniami. Cechą projektu jest połączenie mapy sektorów, rzędów i miejsc z pakietami określającymi zakres wyboru. Trzy przestrzenie pokazane na stronie są przykładowymi danymi demonstracyjnymi; role użytkowników stanowią osobny podział uprawnień.

## Zespół i podział pracy

| Osoba | GitHub | Część projektu | Zadania opisane poniżej |
|---|---|---|---|
| Roman Horbach (58015) | [@zefso](https://github.com/zefso) | Interfejs, mapa, filtry i szczegóły miejsca | [F01](#f01), [F02](#f02), [F03](#f03), [F04](#f04) |
| Viktor Levchenko (58088) | [@he4tegg](https://github.com/he4tegg) | Pakiety, rezerwacja i rezerwacje klienta | [F05](#f05), [F06](#f06), [F07](#f07) |
| Volodymyr Petruk (56086) | [@Petruk-Volodymyr](https://github.com/Petruk-Volodymyr) | Logowanie, role, konta i panel zarządcy | [F08](#f08), [F09](#f09), [F10](#f10), [F11](#f11) |

Każdy właściciel odpowiada również za walidację, obsługę błędów, testy i prezentację swojej części. Podział uzgodniono 27.10.2026.

## Technologia

- Backend i szablony: Python, Django 5.x (`Django>=5.0,<6.0`).
- Frontend: HTML5, CSS3 i JavaScript bez frameworka.
- Budowanie i uruchamianie: brak bundlera JS; Django oraz Docker Compose (Python 3.12 w obrazie).
- Dane: SQLite (miejsca, rezerwacje, konta); treści marketingowe strony głównej pochodzą ze słowników w widoku, a pakiety i cennik ze stałych w `cemetery/reservations.py`.
- API: własne widoki Django zwracające JSON, pobierane przez `fetch` (`/api/miejsca/`, `/api/rezerwacje/`); brak zewnętrznego API biznesowego.
- Fonty: Google Fonts (DM Sans, Playfair Display), z fontami zastępczymi w CSS.

## Stan projektu i etapy

**Aktualizacja 15.12.2026 — poprawki do [issue #11](https://github.com/zefso/CoffinLikeCoffee/issues/11):** F01–F11 są zaimplementowane lokalnie. Panele dodane przez zespół zostały połączone z mapą i rezerwacjami. Poprawiono wyszukiwanie kodów miejsc, walidację formularzy paneli, okno potwierdzenia anulowania oraz zachowanie `next` przy logowaniu i rejestracji. Baza `db.sqlite3` pozostaje lokalna i nie jest już śledzona przez Git.

| Zakres | Stan lokalny | Właściciel |
|---|---|---|
| F01–F04: główna, mapa 2D/3D, piętra 0…−4, filtry i szczegóły | Zaimplementowane; testy mapy i API | Roman |
| F05–F07: pakiety, zapis i anulowanie własnych rezerwacji | Zaimplementowane; walidacja, konflikty i uprawnienia sprawdzone | Viktor |
| F08–F09: logowanie, rejestracja i role | Zaimplementowane; nagłówki zgodne z rolą, bezpieczny powrót przez `next` | Volodymyr |
| F10: `/panel/rezerwacje/` | Lista, filtry, wyszukiwanie, dodawanie, edycja, anulowanie, usuwanie i status zajętego miejsca | Volodymyr |
| F11: `/panel/uzytkownicy/` | Tworzenie kont, zmiana ról i aktywności, ochrona kont administratorów | Volodymyr |

**Weryfikacja:** 63 testy Django i 3 testy Node. W przeglądarce sprawdzono wyszukiwanie, filtr statusu, oznaczanie miejsca jako zajęte, anulowanie klienta i zarządcy, dialog (w tym Escape i powrót fokusu), komunikaty oraz formularz administratora. Widoki klienta i paneli sprawdzono także przy 375 px na osobnej bazie testowej.

**Odbiór na GitHubie:** przejrzyjcie poprawki w PR `dev` → `main` i uzupełnijcie zgłoszenia #4, #8 i #11 po odbiorze. Przed Demo Day pozostają testy z użytkownikami i wdrożenie. [Checklista M2 i dowody weryfikacji](docs/m2-issue-11.md).

**[Mapa stron i podział pracy](docs/mapa-stron.md)** — schemat nawigacji, adresy i checklisty Romana, Viktora oraz Volodymyra. [Kontrakt mapy i rezerwacji](docs/integracja-mapy.md).

- **M1 — Podstawy:** interfejs, konta i role, model miejsc, mapa, filtry i szczegóły.
- **M2 — Obsługa rezerwacji:** pakiety, rezerwacje klienta, panel zarządcy i zarządzanie kontami.
- **M3 — Demo Day:** integracja, testy uprawnień i konfliktów rezerwacji, poprawki dostępności i responsywności, wdrożenie.

Daty M1–M3 zostaną ustalone w Issues zgodnie z harmonogramem zajęć. Wymaganie na 27.10 dotyczy opisu pełnego zakresu i podziału pracy; funkcje poniżej stanowią plan na semestr.

## Funkcjonalności

Opisy znajdują się w README zgodnie z wariantem dopuszczonym przez prowadzącego. Identyfikatory F01–F11 są identyfikatorami planu, nie numerami GitHub Issues.

[Zgłoszenia F01–F11](https://github.com/zefso/CoffinLikeCoffee/issues?q=is%3Aissue+label%3Afunkcja) zawierają właścicieli, kryteria odbioru i priorytety MoSCoW. F01–F08 i F10 mają priorytet MUST, a F09 i F11 mają SHOULD.

| ID | Funkcja i opis | Właściciel | Etap | Stan |
|---|---|---|---|---|
| F01 | [Strona główna i nawigacja](#f01) | @zefso | M1 | Gotowe lokalnie; weryfikacja 25.11 |
| F02 | [Interaktywna mapa](#f02) | @zefso | M1 | 2D/3D i piętra gotowe lokalnie; weryfikacja 25.11 |
| F03 | [Filtrowanie miejsc](#f03) | @zefso | M1 | Dynamiczne dane i URL; weryfikacja 25.11 |
| F04 | [Szczegóły miejsca](#f04) | @zefso | M1 | Wybór i przejście do rezerwacji sprawdzone 25.11 |
| F05 | [Pakiety rezerwacji](#f05) | @he4tegg | M2 | Wybór z mapy, zakres pakietu i komunikat po utracie miejsca |
| F06 | [Rezerwowanie miejsca](#f06) | @he4tegg | M2 | Walidacja pól, podsumowanie i zapis sprawdzone |
| F07 | [Moje rezerwacje](#f07) | @he4tegg | M2 | Lista klienta, powrót na mapę i anulowanie z potwierdzeniem |
| F08 | [Logowanie i wylogowanie](#f08) | @Petruk-Volodymyr | M1 | Sesja i powrót do kroku 4 rezerwacji |
| F09 | [Role i uprawnienia](#f09) | @Petruk-Volodymyr | M1 | Menu zależne od roli i ochrona widoków |
| F10 | [Panel zarządcy](#f10) | @Petruk-Volodymyr | M2 | Lista, filtry, zmiana statusu i formularze obsługi rezerwacji |
| F11 | [Zarządzanie kontami](#f11) | @Petruk-Volodymyr | M2 | Tworzenie kont, zmiana ról i aktywności, ochrona administratorów |

<a id="f01"></a>
### F01. Strona główna i nawigacja

**Właściciel:** Roman Horbach (@zefso).

**Co robi użytkownik:** poznaje projekt, przechodzi między sekcjami, rozwija menu na telefonie i przegląda mini-mapę powierzchni: przybliża kółkiem, przesuwa oraz otwiera szczegóły miejsca na pełnej mapie.

**Widok:** `/`.

**Dane:** opisy stref z `cemetery/views.py`; liczby miejsc i stref liczone w SQLite z `Place`. Karty sumują miejsca na wszystkich piętrach. Mini-mapa pobiera powierzchnię z `GET /api/miejsca/?floor=0`; pełna mapa udostępnia piętra podziemne.

**Najtrudniejsze:** czytelny układ na telefonie i obsługa menu klawiaturą.

**Gotowe, gdy:** sekcje i odnośniki działają, karty kierują do `?level=1/2/3`, menu aktualizuje `aria-expanded`, mini-mapa reaguje na zoom i przesuwanie, a strona nie przewija się poziomo przy 375 px. Liczniki odzwierciedlają bazę także po usunięciu lub dodaniu miejsc.

<a id="f02"></a>
### F02. Interaktywna mapa cmentarza

**Właściciel:** Roman Horbach (@zefso).

**Co robi użytkownik:** przełącza płaski plan 2D z góry i scenę 3D, wybiera piętro, strefę i sektor oraz sprawdza wolne, zarezerwowane i zajęte miejsca. Okrągły przycisk w prawym dolnym rogu rozwija piętra 0…−4; po wyborze lista się zamyka.

**Widok:** działające `/mapa/`.

**Dane:** wspólny model `Place` w SQLite i działające `GET /api/miejsca/`. Układ obu widoków jest wyliczany z rzędów i numerów otrzymanych z API; filtrowanie nie zmienia położenia pozostałych miejsc.

**Najtrudniejsze:** pobieranie danych przez `fetch`, odwzorowanie układu i odświeżenie dostępności.

**Gotowe, gdy:** oba widoki pokazują te same miejsca i zaznaczenie; 2D nie ma perspektywy ani pionowych ścian. Piętra zmieniają dane i otoczenie: trawa, ziemia, kamień, łupek, lawa. Mapa obsługuje ładowanie, pusty wynik i błąd z ponowieniem. Klawiatura pozwala sterować kamerą, przełączać piętro i wybierać miejsca z listy. Escape zamyka przełącznik, a ograniczenie animacji systemowych jest respektowane. Układ działa przy 375 px.

<a id="f03"></a>
### F03. Filtrowanie miejsc

**Właściciel:** Roman Horbach (@zefso).

**Co robi użytkownik:** łączy filtry poziomu, sektora, typu (dzieci/dorośli), pojemności (jednoosobowe/dwuosobowe/rodzinne), jakości gruntu i dostępności oraz resetuje wybór.

**Widok:** panel filtrów na `/mapa/`.

**Dane:** cechy miejsc z własnego API; strefy, sektory i rzędy są tworzone z danych wybranego piętra, bez list A–D/1–4 w HTML. Aktywne filtry, piętro, widok i wybrane miejsce są w URL.

**Najtrudniejsze:** łączenie filtrów i zachowanie ich po odświeżeniu.

**Gotowe, gdy:** wyniki spełniają wszystkie wybrane warunki, odświeżenie i Wstecz/Dalej przywracają stan, a brak wyników pokazuje komunikat i możliwość resetu. Nowe sektory, rzędy oraz numery większe od 8 działają bez zmian w kodzie mapy.

<a id="f04"></a>
### F04. Szczegóły miejsca

**Właściciel:** Roman Horbach (@zefso).

**Co robi użytkownik:** otwiera informacje o miejscu i przechodzi do rezerwacji, jeśli jest dostępne.

**Widok:** panel szczegółów na `/mapa/`.

**Dane:** identyfikator, położenie, typ, pojemność, grunt i status miejsca z API.

**Najtrudniejsze:** synchronizacja zaznaczenia na mapie i aktualnego statusu.

**Gotowe, gdy:** panel pokazuje wybrane miejsce i piętro, nie udostępnia danych osobowych rezerwującego i blokuje rozpoczęcie rezerwacji miejsca zajętego lub zarezerwowanego. Link przekazuje ID do formularza: krok 3, pakiet „Wybrane miejsce”, to samo zaznaczone miejsce i jego piętro w podsumowaniu. Powrót na mapę zachowuje wybór, również dla pięter podziemnych.

<a id="f05"></a>
### F05. Wybór pakietu rezerwacji

**Właściciel:** Viktor Levchenko (@he4tegg).

**Co robi użytkownik:** wybiera typ i pojemność miejsca, poziom, a następnie pakiet: podstawowy (przydział automatyczny, tylko grunt standardowy), sektor, rząd albo konkretne miejsce. Grunt wzmocniony wymaga dopłaty, a dorosły nie może otrzymać miejsca dziecięcego. Przy każdym pakiecie plan miejsc pokazuje pulę, z której serwer przydzieli miejsce; klikalny jest tylko w pakiecie „Wybrane miejsce”.

**Widok:** `/rezerwacje/nowa/`, kroki 1–3 bez logowania.

**Dane:** stałe `LEVEL_OFFERS`, `PACKAGES`, `CAPACITY_FEES` i `REINFORCED_FEE` w `cemetery/reservations.py`; dostępne miejsca z `GET /api/miejsca/`. Cena jest liczona na serwerze.

**Najtrudniejsze:** dynamiczne pola formularza w JS oraz sprawdzenie tych samych ograniczeń na serwerze.

**Gotowe, gdy:** każdy pakiet udostępnia tylko swój zakres wyboru, a serwer odrzuca wybór spoza pakietu:

- **Podstawowy:** miejsce przydzielane automatycznie z gruntu standardowego na wybranym poziomie.
- **Sektor:** wybór sektora i opcjonalnie gruntu wzmocnionego; miejsce przydzielane w sektorze.
- **Rząd:** wybór sektora i rzędu; miejsce przydzielane w rzędzie.
- **Wybrane miejsce:** wybór konkretnego miejsca na planie.
- **Wejście z mapy** (`?miejsce=<id>` z wolnym miejscem) = zaznaczony pakiet „Wybrane miejsce”, krok 3 z zaznaczonym miejscem; miejsce, które przestaje pasować do zmienionego wyboru, daje komunikat.

Projekt obejmuje demonstracyjny wybór pakietu bez rzeczywistej płatności.

<a id="f06"></a>
### F06. Rezerwowanie miejsca

**Właściciel:** Viktor Levchenko (@he4tegg).

**Co robi użytkownik:** zalogowany klient podaje swoje dane oraz dane osoby, dla której jest rezerwacja (albo zaznacza „Rezerwuję dla siebie”), zatwierdza rezerwację i otrzymuje potwierdzenie.

**Widok:** `/rezerwacje/nowa/`, kroki 4–5.

**Dane:** SQLite: rezerwacja powiązana z klientem, miejscem, pakietem, ceną, datą i statusem; `POST /api/rezerwacje/`. PESEL jest sprawdzany przy zapisie (format, suma kontrolna, data, wiek) i nie jest przechowywany. Nie potwierdza to tożsamości.

**Najtrudniejsze:** niedopuszczenie do podwójnej rezerwacji i obsługa błędów `fetch` bez utraty formularza.

**Gotowe, gdy:** poprawny formularz zapisuje rezerwację i zmienia dostępność; błędy pól są czytelne, brak miejsc daje komunikat, a dwie próby rezerwacji tego samego miejsca kończą się najwyżej jednym aktywnym zapisem. Zapis jest chroniony transakcją i ograniczeniami bazy, a żądanie POST używa CSRF. Front: krok 5 pokazuje do sprawdzenia dane osobowe i osobę, dla której jest miejsce (PESEL zamaskowany); błędy są wyświetlane pod polami (`aria-invalid`), a nie w dymkach przeglądarki; dane formularza pozostają po błędzie serwera lub sieci.

<a id="f07"></a>
### F07. Moje rezerwacje

**Właściciel:** Viktor Levchenko (@he4tegg).

**Co robi użytkownik:** przegląda własne rezerwacje, ich status, pakiet i lokalizację miejsca, anuluje aktywną rezerwację i pokazuje miejsce na mapie.

**Widok:** `/moje-rezerwacje/`.

**Dane:** rezerwacje filtrowane na serwerze według zalogowanego klienta.

**Najtrudniejsze:** ochrona danych innych klientów i czytelny pusty stan.

**Gotowe, gdy:** lista pozostaje po odświeżeniu, klient widzi wyłącznie własne dane, a nowe konto otrzymuje komunikat o braku rezerwacji. Przycisk „Anuluj” otwiera okno potwierdzenia (`<dialog>` z fokusem), anulowanie to POST z CSRF tylko dla własnej aktywnej rezerwacji i zwalnia zarezerwowane miejsce (zajęte pozostaje zajęte); link „Pokaż na mapie” prowadzi do `/mapa/?miejsce=<id>`.

<a id="f08"></a>
### F08. Logowanie i wylogowanie

**Właściciel:** Volodymyr Petruk (@Petruk-Volodymyr).

**Co robi użytkownik:** loguje się istniejącym kontem, otrzymuje komunikat przy błędnych danych i wylogowuje się.

**Widok:** `/logowanie/` oraz akcja POST `/wylogowanie/`.

**Dane:** Django auth, hasła haszowane przez Django i sesje serwerowe; klient może założyć konto przez `/rejestracja/`, a administrator tworzy konta w panelu.

**Najtrudniejsze:** walidacja, utrzymanie sesji i przekierowanie do dozwolonego widoku.

**Gotowe, gdy:** poprawne dane rozpoczynają sesję, a po logowaniu z formularza `?next=` przywraca krok 4 i wybór miejsca. Błędne dane wyświetlają komunikat nad polami logowania. Po wylogowaniu chronione strony wymagają ponownego logowania.

<a id="f09"></a>
### F09. Role i uprawnienia

**Właściciel:** Volodymyr Petruk (@Petruk-Volodymyr).

**Co robi użytkownik:** jako gość widzi „Zaloguj” i „Zarejestruj się”. Klient widzi „Moje rezerwacje” i „Wyloguj się”. Zarządca ma dodatkowo „Panel zarządcy”, a administrator widzi oba panele, w tym „Panel administratora”.

**Widok:** nawigacja i wszystkie chronione widoki oraz API.

**Dane:** grupy i uprawnienia Django; klient ma własne rezerwacje, zarządca obsługuje wszystkie rezerwacje, administrator zarządza kontami i rolami.

**Najtrudniejsze:** weryfikacja uprawnień również dla ręcznych żądań, nie tylko ukrywanie przycisków.

**Gotowe, gdy:** niezalogowany użytkownik nie wykonuje operacji chronionych, klient nie otwiera paneli pracowników, a brak uprawnień blokuje również bezpośrednie żądania do API.

<a id="f10"></a>
### F10. Panel zarządcy — rezerwacje i dostępność

**Właściciel:** Volodymyr Petruk (@Petruk-Volodymyr).

**Co robi użytkownik:** zarządca przegląda, dodaje, edytuje i usuwa rezerwacje; na pełnej mapie sprawdza stan miejsc oraz oznacza miejsce jako zajęte.

**Widok:** `/panel/rezerwacje/` z formularzami dodawania i edycji na tej samej stronie. Filtry obejmują status, klienta, dane kontaktowe i kod miejsca (także podziemnego).

**Minimum M1/M2:** lista z filtrem statusu i możliwość oznaczenia zarezerwowanego miejsca jako zajętego. Dodawanie i edycja są rozszerzeniem tego zakresu.

**Dane:** wspólne modele miejsc, klientów i rezerwacji; mapa korzysta z komponentu F02.

**Najtrudniejsze:** zachowanie spójności statusów i wykorzystanie reguł rezerwacji F06 również w panelu.

**Gotowe, gdy:** CRUD zapisuje dane, usunięcie wymaga potwierdzenia, zwolnienie rezerwacji aktualizuje dostępność i nie zwalnia miejsca oznaczonego jako zajęte, a konflikty nie tworzą podwójnych rezerwacji.

<a id="f11"></a>
### F11. Zarządzanie kontami i rolami

**Właściciel:** Volodymyr Petruk (@Petruk-Volodymyr).

**Co robi użytkownik:** administrator tworzy konta, dezaktywuje je oraz nadaje i odbiera rolę zarządcy.

**Widok:** `/panel/uzytkownicy/`. Tabela pokazuje login, e-mail, role, aktywność i akcje. Rolę wybiera się z listy, a dezaktywacja wymaga potwierdzenia.

**Dane:** użytkownicy, grupy i status aktywności w Django auth.

**Najtrudniejsze:** kontrola zmian uprawnień i ochrona ostatniego aktywnego administratora.

**Gotowe, gdy:** zmiana roli działa przy następnym żądaniu, nieaktywne konto traci dostęp, inni użytkownicy nie mogą zmieniać ról, a ostatni administrator nie może odebrać sobie dostępu.

## Architektura

**Obecnie:** strony `/` i `/mapa/` są renderowane przez Django. Mapa pobiera miejsca z SQLite przez `/api/miejsca/`; model `Place` przechowuje położenie, cechy i status. Filtry i wybór miejsca są w URL. Dane marketingowe głównej strony pozostają demonstracyjne.

**Rezerwacje:** `/rezerwacje/nowa/`, `/moje-rezerwacje/` i `POST /api/rezerwacje/` działają. Kroki 1–3 są publiczne, a wybór klienta jest w URL, więc przetrwa logowanie; dane osobowe nie trafiają do URL. Walidacja jest w `cemetery/forms.py`, logika zapisu i cennik w `cemetery/reservations.py`, a przed podwójną rezerwacją chronią warunkowy `UPDATE` i częściowy unikalny indeks. `Reservation` przechowuje cenę z chwili rezerwacji; PESEL nie jest zapisywany.

**Dostęp:** `/logowanie/`, `/rejestracja/` i POST `/wylogowanie/` istnieją. Panel zarządcy jest pod `/panel/rezerwacje/`, a administratora pod `/panel/uzytkownicy/`. Grupy z migracji to Klient, Zarządca i Administrator; superuser ma dostęp do obu paneli. Panel chroni własne konto i wszystkie konta administratorów przed zmianą roli lub dezaktywacją. Pierwsze konto administratora utwórz poleceniem `python manage.py createsuperuser`.

**Dane i stan:** SQLite przechowuje miejsca, rezerwacje i konta; pakiety i cennik są stałymi w kodzie. Serwer jest źródłem prawdy dla dostępności i uprawnień. JS obsługuje mapę, formularz, ładowanie i błędy; `fetch` pobiera JSON oraz wysyła rezerwacje. Filtry są w URL, sesja w mechanizmie Django, a hasła i dane rezerwacji nie trafiają do localStorage. F02 i F06 wymagają wspólnego modelu miejsca; F06 oraz F10 używają tej samej logiki zapisu.

```text
cemetery/                  modele, widoki, routing i testy
cemetery/map_views.py      mapa i API miejsc
cemetery/reservations.py   cennik, pakiety, zapis i anulowanie rezerwacji (wspólne z F10)
cemetery/forms.py          walidacja rezerwacji i PESEL
cemetery/panel_forms.py    formularze zarządcy i administratora
cemetery/reservation_views.py  formularz, API rezerwacji i lista klienta
cemetery_site/             ustawienia Django, główny routing i WSGI
templates/cemetery/       szablony HTML
static/css/               style: site.css, map.css, reservation.css
static/js/                site.js (menu), map.js, map-3d.js, mini-map.js, reservation.js
manage.py                 polecenia Django
requirements.txt          zależności Python
Dockerfile                obraz aplikacji
docker-compose.yml        lokalne uruchamianie w kontenerze
```

## Uruchomienie

### Docker

Wymagany działający Docker z Compose:

```bash
docker compose up --build
```

Otwórz http://localhost:8080/. Docker wykonuje migracje przed startem. Zatrzymanie: `Ctrl+C`; ponowny start: `docker compose up`. Baza pozostaje lokalnie dzięki montowaniu katalogu projektu.

### Bez Dockera

Zalecany Python 3.12, zgodny z obrazem Docker:

```bash
python -m venv .venv
```

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Następnie:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_places
python manage.py check
python manage.py runserver 8080
```

Otwórz http://127.0.0.1:8080/.

Po pobraniu zmian uruchom `python manage.py migrate` oraz `python manage.py seed_places`. Migracja 0004 przypisuje istniejące miejsca do piętra 0 bez zmiany ID i rezerwacji. Seeder dodaje brakujące miejsca na piętrach 0…−4 (łącznie 1340 w pustej bazie); zachowuje istniejące dane. Samą powierzchnię można uzupełnić przez `python manage.py seed_places --floors 0`. Testy: `python manage.py test`, geometria mapy: `node --test tests/`. Zapis rezerwacji wymaga zalogowania.

### Zmienne środowiskowe

| Zmienna | Lokalnie | Znaczenie |
|---|---|---|
| `DJANGO_SECRET_KEY` | Domyślna wartość wyłącznie developerska | Na wdrożeniu ustaw własny sekret poza repo |
| `DJANGO_DEBUG` | `1` | Na wdrożeniu ustaw `0` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Lista hostów oddzielona przecinkami |

Ustawienia czytają zmienne procesu; plik `.env` nie jest automatycznie ładowany. Nie commitujemy sekretów, środowiska wirtualnego, bazy ani plików `__pycache__`.

## Scenariusz odbioru rezerwacji (issue #4)

1. Jako gość otwórz `/mapa/`, ustaw filtry i wybierz wolne miejsce. Z jego szczegółów przejdź do rezerwacji. Formularz ma otworzyć krok 3 z zaznaczonym pakietem „Wybrane miejsce” i kodem miejsca w podsumowaniu.
2. Sprawdź link „Mapa miejsc”. Ma przywrócić filtry i wybrane miejsce. Po ponownym wejściu do rezerwacji zmień pakiet na „Podstawowy”. Formularz powinien usunąć wybór konkretnego miejsca i pokazać komunikat z jego kodem. Przywróć pakiet „Wybrane miejsce” i wybierz miejsce na planie.
3. Przejdź do kroku 4 i zaloguj się przyciskiem „Zaloguj się, aby kontynuować”. Formularz ma przywrócić krok 4 i ten sam wybór. Naciśnij „Dalej” przy pustych polach i sprawdź komunikaty pod polami. Uzupełnij dane testowe i sprawdź w kroku 5 kontakt, dane osoby, dla której jest miejsce, oraz zamaskowany PESEL.
4. Potwierdź i sprawdź nowy wpis w „Moich rezerwacjach”. „Zobacz na mapie” powinno otworzyć to samo miejsce. Na liście anuluj rezerwację, potwierdź w oknie i sprawdź, czy status zmienił się na „Anulowana”, a miejsce jest ponownie wolne.
5. Powtórz przegląd przy szerokości 375 px. Sprawdź, czy filtry mapy i plan miejsc w kroku 3 mieszczą się na ekranie, a komunikat w formularzu jest przy przyciskach.

Sprawdzenie techniczne 17.12.2026 na osobnej bazie demonstracyjnej objęło powrót z logowania, podsumowanie, zapis i anulowanie. Przy 375 px mapa i krok 3 mieściły się na ekranie. Po zmianie pakietu komunikat zawierał kod miejsca, a jego identyfikator znikał z adresu formularza.

Wynik przeglądu zespołu zapiszcie w [issue #4](https://github.com/zefso/CoffinLikeCoffee/issues/4). Dołączcie link do wersji sprawdzanej na GitHubie i zaznaczcie wykonane punkty.

## Materiały do odbioru M2

- [Lean Canvas Horyzont](docs/lean-canvas.md) przedstawia segmenty, propozycję wartości i założenia do sprawdzenia podczas pilotażu.
- [Scenariusz i protokół testu użyteczności](docs/test-uzytecznosci.md) obejmuje osobne zadania klienta i zarządcy. Po sesjach wyniki należy dopisać w [zgłoszeniu #8](https://github.com/zefso/CoffinLikeCoffee/issues/8).

## Komunikacja i plan kolejnych zajęć

Pytania, problemy, blokady i ustalenia zapisujemy w [GitHub Issues](https://github.com/zefso/CoffinLikeCoffee/issues). Aktualnym punktem odniesienia są [uwagi prowadzącego #11](https://github.com/zefso/CoffinLikeCoffee/issues/11). Opisy funkcji powyżej są pełnym planem; jeśli przeniesiemy je do Issues, każda funkcja otrzyma osobne zgłoszenie, jednego assignee, milestone M1/M2 oraz etykietę `funkcja`.

Każda osoba commituje własną pracę regularnie, z identyfikatorem funkcji i polskim opisem, np. `F03: dodaj filtrowanie miejsc według pojemności` (po utworzeniu Issue także z jego numerem).

Na kolejnych ćwiczeniach każda osoba przedstawia: co zrobiła i jak, które kryteria gotowości spełniła, co pozostało oraz co ją blokuje. Przed Demo Day właściciele sprawdzają swoje funkcje, wspólnie testujemy pełny przebieg rezerwacji i usuwamy błędy. Plan testów obejmuje również błędy sieci, brak miejsc, dostęp cudzym kontem, zmianę roli i równoczesne rezerwacje.

## Wdrożenie

Publiczna wersja demonstracyjna nie została jeszcze wdrożona. Link należy uzupełnić najpóźniej na Demo Day. Docker Compose służy obecnie do lokalnego uruchamiania serwera developerskiego; wdrożenie wymaga konfiguracji produkcyjnej i obsługi plików statycznych.
