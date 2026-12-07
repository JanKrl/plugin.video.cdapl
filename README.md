# plugin.video.cdapl (CDA.pl + CDA TV dla Kodi)

Community fork wtyczki **CDA.pl + CDA TV** bazujący na wersji `1.14` autorstwa **mbebe** ([mbebe/blomqvist](https://github.com/mbebe/blomqvist)), udostępniany na licencji **GNU General Public License v2** (szczegóły w `LICENSE.txt`). Wewnętrzne ID dodatku w Kodi pozostaje `plugin.video.cdaplMB`, aby aktualizacje zachowywały ustawienia i historię istniejących instalacji.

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

1. Pobierz plik **`plugin.video.cdaplMB-1.15.zip`** z zakładki [**Releases**](https://github.com/JanKrl/plugin.video.cdapl/releases).
2. W Kodi przejdź do: **Dodatki → Instaluj z pliku ZIP** (*Add-ons → Install from zip file*) i wskaż pobrany plik `.zip`.
3. Dla materiałów ze strumieniem adaptacyjnym (HLS / DASH) upewnij się, że w Kodi zainstalowany i włączony jest dodatek binarny **`inputstream.adaptive`** (VideoPlayer InputStream).
4. W ustawieniach wtyczki wpisz dane swojego konta CDA.

---

## Licencja i podziękowania

- Oryginalny autor: **mbebe** ([github.com/mbebe/blomqvist](https://github.com/mbebe/blomqvist))
- Licencja: **GNU General Public License v2** ([LICENSE.txt](LICENSE.txt))
