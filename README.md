# plugin.video.cdapl (CDA.pl + CDA TV dla Kodi)

Community fork wtyczki **CDA.pl + CDA TV** bazujący na wersji `1.14` (`plugin.video.cdaplMB`) autorstwa **mbebe** ([mbebe/blomqvist](https://github.com/mbebe/blomqvist)), udostępniany na licencji **GNU General Public License v2** (szczegóły w `LICENSE.txt`).

> *English note:* Community fork of `plugin.video.cdaplMB` v1.14 by `mbebe` under GNU GPL v2, adding adaptive HLS playback fallback (`quality_adaptive` + `inputstream.adaptive`), search bugfixes, smart episode format expansion (`10x19` → `s10e19`), direct CDA URL/ID lookup, search history, and recently watched history.

---

## Co nowego / poprawki względem wersji 1.14 (`v1.15`)

- **Odtwarzanie materiałów bez listy `qualities` (seriale / wideo społecznościowe):**
  - Zabezpieczenie przed błędem `ValueError: max() arg is an empty sequence` w `PlayVid`.
  - Fallback na obiekt `quality_adaptive` z priorytetem strumienia **HLS (`manifest_apple` / `.m3u8`)** i obsługą przez **`inputstream.adaptive`** (poprawne działanie audio i płynne przewijanie/seeking).
- **Naprawa wyszukiwarki i list folderów:**
  - Zabezpieczenie przed `AttributeError: 'NoneType' object has no attribute 'get'`, gdy API CDA zwraca pustą listę bez klucza `paginator`.
  - Dodanie brakującego `xbmcplugin.endOfDirectory` przy pustych wynikach oraz poprawa kodowania fraz przez `quote_plus`.
  - Naprawa paginacji kolejnych stron wyników wyszukiwania (`szukaj_page`).
  - Automatyczne odświeżanie tokenu OAuth w `getJson` przy HTTP `401`.
- **Inteligentne wyszukiwanie odcinków:**
  - Automatyczne rozpoznawanie zapisów typu `10x19`, `s10e19`, `s10 e19`, `sezon 10 odcinek 19` i przeszukiwanie najpopularniejszych wariantów na CDA (z `s10e19` na czele oraz fallbackiem do samego numeru odcinka, gdy nazwa serialu w zapytaniu nie daje trafień).
- **Wklejanie linku lub ID CDA w polu wyszukiwania:**
  - Wpisanie pełnego adresu (`https://www.cda.pl/video/...`) lub samego ID wideo otwiera od razu materiał do odtworzenia wraz ze skrótem do całego folderu autora.
- **Historia wyszukiwania i ostatnio oglądanych:**
  - Ostatnie wyszukiwania dostępne bezpośrednio w menu **Szukaj** (z możliwością usuwania pojedynczych wpisów i czyszczenia historii).
  - Pozycja **Ostatnio oglądane** w menu głównym wtyczki ze skrótami do folderu odcinków i folderów autora.

---

## Instalacja w Kodi

### Opcja 1: Z repozytorium Kodi (zalecana – automatyczne aktualizacje)

1. W Kodi przejdź do **Ustawienia (ikona koła zębatego) → Menedżer plików → Dodaj źródło** i wpisz adres:
   `https://jankrl.github.io/plugin.video.cdapl/`
   (np. pod nazwą `cdapl`).
2. Przejdź do **Dodatki → Instaluj z pliku ZIP**, wybierz dodane źródło `cdapl` i zainstaluj **`repository.jankrl.cdapl-1.0.0.zip`**.
3. Następnie wejdź w **Dodatki → Instaluj z repozytorium → JanKrl CDA.pl Repository → Wtyczki wideo → CDA.pl + CDA TV → Zainstaluj**.
4. Wtyczka będzie automatycznie pobierać aktualizacje przy kolejnych wydaniach.

### Opcja 2: Ręczna instalacja z pliku ZIP

1. Pobierz plik **`plugin.video.cdapl-1.15.zip`** z zakładki [**Releases**](https://github.com/JanKrl/plugin.video.cdapl/releases) (lub bezpośrednio z `https://jankrl.github.io/plugin.video.cdapl/`).
2. W Kodi przejdź do: **Dodatki → Instaluj z pliku ZIP** (*Add-ons → Install from zip file*) i wskaż pobrany plik `.zip`.

### Konfiguracja po instalacji

- Dla materiałów ze strumieniem adaptacyjnym (HLS / DASH) upewnij się, że w Kodi zainstalowany i włączony jest dodatek binarny **`inputstream.adaptive`** (VideoPlayer InputStream).
- W ustawieniach wtyczki wpisz dane swojego konta CDA.

---

## Licencja i podziękowania

- Oryginalny autor: **mbebe** ([github.com/mbebe/blomqvist](https://github.com/mbebe/blomqvist))
- Licencja: **GNU General Public License v2** ([LICENSE.txt](LICENSE.txt))
