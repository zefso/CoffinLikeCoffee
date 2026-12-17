# Mapa stron i podział pracy

Stan lokalnej implementacji: **15.12.2026**. Wszystkie zaplanowane widoki istnieją; ostatnie poprawki dotyczą [issue #11](https://github.com/zefso/CoffinLikeCoffee/issues/11). [Checklista M2 i wyniki testów](m2-issue-11.md).

**GOTOWE LOKALNIE** oznacza zaimplementowany i sprawdzony zakres. Publikacja zmian, review, scalenie z `main` oraz testy z użytkownikami pozostają osobnymi zadaniami.

## Schemat

Schemat Mermaid można oglądać bezpośrednio na GitHubie. Formularze P07 są częścią panelu P06. Linki do paneli pojawiają się w nagłówku wyłącznie dla odpowiednich ról; po logowaniu użytkownik wraca do adresu `next`, a bez niego do swoich rezerwacji.

```mermaid
flowchart TD
    subgraph roman["Roman Horbach · @zefso"]
        home["P01 · Strona główna /<br/>GOTOWE LOKALNIE"]
        map["P02 · Mapa /mapa/<br/>2D / 3D · PIĘTRA 0…−4<br/>GOTOWE LOKALNIE"]
        filters["Filtry z danych + szczegóły<br/>GOTOWE LOKALNIE"]
    end
    subgraph viktor["Viktor Levchenko · @he4tegg"]
        booking["P03 · Nowa rezerwacja<br/>/rezerwacje/nowa/<br/>GOTOWE LOKALNIE"]
        mine["P04 · Moje rezerwacje<br/>/moje-rezerwacje/<br/>GOTOWE LOKALNIE"]
    end
    subgraph volodymyr["Volodymyr Petruk · @Petruk-Volodymyr"]
        login["P05 · Logowanie /logowanie/<br/>GOTOWE LOKALNIE"]
        manager["P06 · Panel zarządcy<br/>/panel/rezerwacje/<br/>GOTOWE LOKALNIE"]
        edit["P07 · Formularze w panelu<br/>Dodawanie / edycja<br/>GOTOWE LOKALNIE"]
        accounts["P08 · Konta i role<br/>/panel/uzytkownicy/<br/>GOTOWE LOKALNIE"]
        register["P09 · Rejestracja /rejestracja/<br/>GOTOWE LOKALNIE"]
    end
    home --> map
    map --- filters
    map -->|ID miejsca · krok 3| booking
    booking -->|Logowanie przed zapisem| login
    login <-->|Zachowany adres powrotu| register
    login -->|Sesja i powrót next| booking
    booking -->|Zapis i potwierdzenie| mine
    mine -->|Nowa rezerwacja| booking
    mine -->|Pokaż miejsce| map
    home -->|Nagłówek · zarządca| manager
    home -->|Nagłówek · administrator| accounts
    manager --> edit
    edit -->|Zapis lub błędy walidacji| manager
    manager -->|Podgląd dostępności| map
    classDef done fill:#dcfce7,stroke:#15803d,color:#14532d
    class home,map,filters,booking,mine,login,manager,edit,accounts,register done
```

## Lista stron

P01–P09 oznaczają widoki, a F01–F11 funkcje z [README](../README.md#funkcjonalności). Właściciele odpowiadają również za testy i prezentację swoich części.

| Gotowe lokalnie | ID | Strona i adres | Właściciel | Zakres |
|---|---|---|---|---|
| ☑ | P01 | Główna `/` | Roman | F01: sekcje, menu, liczniki z bazy i mini-mapa 2D |
| ☑ | P02 | Mapa `/mapa/` | Roman | F02–F04: 2D/3D, piętra, filtry w URL, szczegóły i link do rezerwacji |
| ☑ | P03 | Nowa rezerwacja `/rezerwacje/nowa/` | Viktor | F05–F06: pakiet, dane, walidacja, cena i zapis |
| ☑ | P04 | Moje rezerwacje `/moje-rezerwacje/` | Viktor | F07: własne dane, anulowanie z potwierdzeniem i link do mapy |
| ☑ | P05 | Logowanie `/logowanie/` | Volodymyr | F08–F09: sesja, błędy, bezpieczne `next`, wylogowanie POST |
| ☑ | P06 | Panel zarządcy `/panel/rezerwacje/` | Volodymyr | F10: lista, filtry, wyszukiwanie, anulowanie, usuwanie i status zajętego miejsca |
| ☑ | P07 | Formularze na stronie P06 | Volodymyr | F10: dodawanie z regułami F06 i edycja danych kontaktowych z walidacją |
| ☑ | P08 | Konta `/panel/uzytkownicy/` | Volodymyr | F11: tworzenie, dezaktywacja, zmiana roli i ochrona administratorów |
| ☑ | P09 | Rejestracja `/rejestracja/` | Volodymyr | F08: konto klienta, błędy formularza i zachowanie adresu powrotu |

## Roman — interfejs i mapa

- [x] Strona główna, menu mobilne, liczniki z bazy i linki do stref.
- [x] Mini-mapa powierzchni: przesuwanie i zoom, nieruchoma instrukcja obsługi.
- [x] Plan 2D z góry i scena 3D; piętra 0…−4 i otoczenie każdego piętra.
- [x] Filtry, dynamiczne sektory/rzędy, stan w URL, błędy sieci i puste wyniki.
- [x] Szczegóły miejsca oraz to samo ID i piętro w kroku 3 rezerwacji.
- [x] Klawiatura, ograniczenie animacji i układ 375 px.

[Kontrakt i weryfikacja mapy](integracja-mapy.md).

## Viktor — rezerwacje klienta

- [x] Pakiety, cennik i zakres wyboru zgodny z pakietem.
- [x] Integracja z mapą i zachowanie wyboru podczas logowania.
- [x] Dane rezerwującego i osoby, dla której jest miejsce; PESEL sprawdzany bez zapisu.
- [x] Zapis przez `fetch`, błędy pól, konflikt rezerwacji i brak miejsc.
- [x] Lista własnych rezerwacji z rzeczywistymi danymi kontaktowymi rezerwacji.
- [x] Anulowanie własnej aktywnej rezerwacji: POST, CSRF, dialog i spójny status miejsca.

## Volodymyr — dostęp i panele

- [x] Logowanie, rejestracja, bezpieczne `next` i wylogowanie POST.
- [x] Role w nagłówku, blokowanie paneli dla klienta i brak dostępu bez logowania.
- [x] Panel zarządcy: lista, status, klient, wyszukiwanie po kontakcie i kodzie miejsca.
- [x] Dodawanie i edycja z walidacją i zachowaniem danych po błędzie.
- [x] Anulowanie, usuwanie z potwierdzeniem oraz oznaczenie miejsca jako zajętego.
- [x] Tworzenie kont, nadawanie i odbieranie roli zarządcy, dezaktywacja z potwierdzeniem.
- [x] Ochrona własnego konta i wszystkich kont administratorów przed odebraniem dostępu w panelu.

## Co pozostało zespołowi

- [ ] Commit i push poprawek, review przez drugą osobę, PR `dev` → `main`.
- [ ] Aktualizacja i odbiór zgłoszeń #8/#11 na GitHubie.
- [ ] Omówienie własnego kodu na zajęciach 16.12.
- [ ] Test użyteczności z dwiema osobami i poprawki z obserwacji.
- [ ] Wdrożenie demonstracyjne i końcowy test przed Demo Day.

Rzeczywiste płatności pozostają poza zakresem. Statusy lokalne aktualizujemy po sprawdzeniu kryteriów funkcji, błędów i uprawnień; nie oznaczają automatycznie publikacji ani zamknięcia Issue.
