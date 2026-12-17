# Test użyteczności Horyzont z dwiema osobami

Celem jest ustalenie, czy jedna osoba samodzielnie zarezerwuje i zwolni miejsce, a druga znajdzie aktywną rezerwację i oznaczy miejsce jako zajęte. Zaplanuj około 10–15 minut na osobę. [Zadanie #8](https://github.com/zefso/CoffinLikeCoffee/issues/8)

## Przygotowanie dla moderatora

1. Zapisz datę, identyfikator testowanej wersji i urządzenie. Uruchom aplikację w osobnej kopii projektu z nową bazą testową. W tej kopii wykonaj `python manage.py migrate`, `python manage.py seed_places` i `python manage.py createsuperuser`, a potem uruchom serwer poleceniem `python manage.py runserver 8080`.
2. W panelu administratora utwórz konta testowe klienta, zarządcy i drugiego klienta. Sprawdź, czy na mapie jest wolne miejsce w strefie cenowej 1, w rzędzie 2. Zapisz jego kod do kontroli po sesji.
3. Na koncie drugiego klienta utwórz aktywną rezerwację dotyczącą innego miejsca. Zapisz kod miejsca i potwierdź, że jego status to „Zarezerwowane”. Zostaw tę rezerwację aktywną na potrzeby drugiej sesji.
4. Przygotuj dane demonstracyjne klienta oraz fikcyjny PESEL testowy z `ADULT_PESEL` w `cemetery/tests.py` do rezerwacji dla osoby dorosłej. Uczestnikom udostępnij wyłącznie ich konta testowe i dane demonstracyjne. W protokole używaj oznaczeń U1 i U2.
5. Poproś uczestnika, by mówił, czego szuka i czego oczekuje po kliknięciu. Czytaj tylko polecenie dla uczestnika. W razie utknięcia zapytaj, czego szuka. Każdą dodatkową podpowiedź zaznacz w protokole. Po zadaniu poproś o ocenę łatwości od 1 do 5 oraz jedną rzecz, która była niejasna.

## U1 — klient

**Punkt startowy** — strona główna w nowej sesji, dane konta klienta dostępne na karcie testowej.

> Zarezerwuj dla siebie wolne miejsce w rzędzie 2 w strefie 1. Użyj danych testowych z karty. Następnie znajdź rezerwację na swoim koncie i anuluj ją.

**Sprawdza moderator**

- Czy uczestnik odnajduje właściwą strefę i rząd oraz rozpoznaje wolne miejsce?
- Czy po logowaniu potrafi kontynuować rezerwację i rozpoznaje potwierdzenie zapisu?
- Czy dociera do własnej rezerwacji, rozumie okno potwierdzenia anulowania i kończy operację?
- Po zadaniu zweryfikuj, że właściwa rezerwacja ma status „Anulowana” i to samo miejsce jest wolne na mapie po odświeżeniu. Zapisz kod wybranego miejsca oraz czas od przeczytania polecenia do zakończenia.

## U2 — zarządca

**Punkt startowy** — strona główna w osobnej sesji, konto zarządcy i kod miejsca z aktywną rezerwacją przygotowaną wcześniej.

> Znajdź aktywne rezerwacje. Odszukaj rezerwację miejsca z kodem podanym na karcie i oznacz to miejsce jako zajęte. Sprawdź, czy zmiana została zapisana.

**Sprawdza moderator**

- Czy uczestnik odnajduje panel i zawęża listę do aktywnych rezerwacji?
- Czy rozpoznaje kartę z właściwym kodem i odróżnia status miejsca od statusu rezerwacji?
- Czy zmienia status właściwego miejsca na „Zajęte” i potrafi wskazać potwierdzenie?
- Po zadaniu zweryfikuj status „Zajęte” dla tego samego kodu po odświeżeniu panelu. Zapisz czas i ewentualne podpowiedzi.

## Protokół do wypełnienia po sesjach

Data: __________ · Wersja aplikacji: __________ · Moderator: __________

| Sesja | Urządzenie | Wynik | Czas | Podpowiedzi | Ocena 1–5 | Obserwacja i proponowana poprawka |
| --- | --- | --- | --- | --- | --- | --- |
| U1 — klient |  |  |  |  |  |  |
| U2 — zarządca |  |  |  |  |  |  |

Wynik oznacz jako „samodzielnie”, „z pomocą” lub „nieukończone”. Po obu sesjach wpisz do zgłoszenia #8 krótki wniosek, najważniejszy problem z każdej sesji, identyfikator wersji oraz linki do ewentualnych poprawek. Wyniki pozostają do uzupełnienia po rzeczywistym teście.
