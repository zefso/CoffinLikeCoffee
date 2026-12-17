# M2 — realizacja issue #11

Stan lokalny: **15.12.2026**. Źródło: [Pomoc PM: ostatnia prosta do M2](https://github.com/zefso/CoffinLikeCoffee/issues/11). Bazą poprawek jest commit zespołu `34aaa9a` z gałęzi `dev`.

## Zakres techniczny

- [x] Trasa POST `/moje-rezerwacje/<id>/anuluj/`; zachowano starszy alias.
- [x] Klient anuluje tylko własną aktywną rezerwację, zarządca może anulować cudzą. POST `from=panel` wraca do panelu.
- [x] Wspólne `cancel_reservation`: zarezerwowane miejsce staje się wolne; zajęte pozostaje zajęte. Usuwanie w panelu korzysta z tej samej reguły.
- [x] Dialog anulowania działa na obu listach; Escape i „Nie” przywracają fokus. Treść uwzględnia zajęte miejsce.
- [x] F09: kontekst `is_manager` / `is_admin`, odpowiednie linki w nagłówkach i kontrola dostępu po stronie serwera.
- [x] F10: lista wszystkich rezerwacji, status, klient, wyszukiwanie po ID, kontakcie i kodzie miejsca. Kod powstaje w zapytaniu SQL z rzeczywistych pól, bo `Place.code` jest właściwością Pythona.
- [x] F10: dodawanie używa `ReservationForm` i `create_reservation`; edycja sprawdza długość danych, e-mail i telefon. Błąd pozostawia dane w formularzu.
- [x] F10: przejście `reserved` → `occupied` i komunikat wyniku; brak tej akcji na anulowanych rezerwacjach.
- [x] Karty klienta pokazują kontakt zapisany w rezerwacji, a dane konta w osobnej sekcji.
- [x] Django messages: aplikacja, middleware, kontekst i komunikaty w panelach.
- [x] Dodatkowo F11: walidacja formularza konta, potwierdzenie dezaktywacji i testy ochrony administratorów.
- [x] Logowanie i rejestracja zachowują lokalne `next`, również po błędzie; zewnętrzne przekierowania są odrzucane.
- [x] `db.sqlite3` usunięta z indeksu Git; lokalny plik zachowany. `.gitignore` obejmuje bazę i jej pliki pomocnicze.
- [x] README i mapa stron opisują aktualne adresy paneli oraz stan implementacji.

## Sprawdzenie

```bash
python manage.py test
node --test tests/
python manage.py check
python manage.py makemigrations --check --dry-run
```

Wynik: **63 testy Django i 3 testy JavaScript**, bez błędów konfiguracji i bez brakujących migracji. `tests/index.js` pozwala uruchomić dokładnie polecenie Node z issue także w Node 24. Poprzednie testy paneli miały nieaktualne adresy i tworzyły grupy istniejące już po migracji; zostały poprawione. Dodatkowe regresje są w `cemetery/test_panels.py`.

Na osobnej bazie demonstracyjnej sprawdzono w przeglądarce:

- logowanie z powrotem do żądanego panelu oraz nagłówki klienta, zarządcy i administratora;
- wyszukiwanie kodu `P-2/1-A-01-02` i filtrowanie anulowanych rezerwacji;
- oznaczenie miejsca jako zajęte, anulowanie przez zarządcę i pozostawienie zajętego miejsca;
- anulowanie przez klienta, dialog, Escape, powrót fokusu i potwierdzenie na liście;
- błąd nazwy użytkownika w formularzu administratora;
- widoki paneli i klienta przy 375 px bez poziomego przewijania całej strony; tabela kont przewija się we własnym obszarze.

To sprawdzenie techniczne w przeglądarce, a nie test użyteczności z dwiema osobami ani test fizycznego telefonu. Baza użytkownika nie służyła do zapisu danych testowych.

## Do wykonania zespołowo / na GitHubie

- [ ] Commit i push poprawek na `dev`.
- [ ] Review przez drugą osobę oraz PR `dev` → `main`; po weryfikacji scalenie. `main` zawiera już PR #10, ale nie zawiera jeszcze commita `34aaa9a` i tych poprawek.
- [ ] Uzupełnić #8/#11 linkiem do PR i wynikiem testów; zamknąć zgłoszenia po odbiorze. Nie zamknięto ich automatycznie.
- [ ] Każdy autor przygotowuje omówienie swojej części na code review 16.12; opis odpowiedzialności pozostaje w README.
- [ ] Przed Demo Day: test użyteczności z dwiema osobami, poprawki z obserwacji i wdrożenie demonstracyjne.

Proponowany komunikat commita:

```text
M2: popraw panele, anulowanie i testy; usuń bazę z repo (#11)
```
