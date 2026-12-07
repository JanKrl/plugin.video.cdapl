# AGENTS.md

Instructions for AI coding agents working on this repository.

## Overview & License

- **Project:** Kodi 21+ (Python 3) video addon for CDA.pl and CDA TV (`CDA.pl + CDA TV`).
- **Lineage & License:** Community fork of `mbebe/blomqvist` (`plugin.video.cdaplMB` v1.14), licensed under **GNU General Public License v2** (`LICENSE.txt`). Preserve license headers/files and attribution to `mbebe`.
- **Addon ID & Repo Name:** Both the GitHub repository and the Kodi addon ID in `addon.xml` (`id="plugin.video.cdapl"`), `plugin://plugin.video.cdapl/` URLs, and the top-level directory inside release `.zip` packages are `plugin.video.cdapl`.

## Repository Layout

- `main.py` — Plugin entry point, router (`router()`), CDA API client (`getJson()`, `LogowanieCda()`), search (`SmartSearch()`, `expand_episode_queries()`, `extract_cda_video_id()`), directory listings (`ListContent()`, `ListFolders()`, `getFolder()`, `ListSeriale()`), playback (`PlayVid()`), and local history (`WatchHistory()`, `SEARCH_HISTORY_FILE`, `WATCH_HISTORY_FILE`).
- `serverHTTP.py` — Background Kodi service (`xbmc.service`) for local HTTP proxy/streaming helpers.
- `addon.xml` — Kodi addon manifest, dependencies (`script.module.requests`, `script.module.inputstreamhelper`), version, and metadata.
- `changelog.txt` — Human-readable release notes (newest version at top).
- `resources/settings.xml` — Addon settings schema only (default values must remain empty).
- `resources/lib/cmf3.py` / `cmf2.py` — DOM parsing helpers (`cmf3` for Python 3, `cmf2` legacy Python 2).

## CDA API & Kodi Pitfalls

1. **Adaptive Playback (`quality_adaptive` + `inputstream.adaptive`):**
   - Community/user-uploaded videos and series often return `qualities: []` and `file: null`, providing adaptive streams under `quality_adaptive` instead.
   - Always check `if qualities:` before calling `max(qualities, ...)`.
   - When falling back to `quality_adaptive`, prefer **HLS (`manifest_apple` / `.m3u8`)** over DASH (`.mpd`) and configure `inputstream.adaptive` (`inputstream.adaptive.manifest_type` = `hls` or `mpd`, `play_item.setContentLookup(False)`).
   - Do not switch priority back to `.mpd` (CDA's separate audio tracks stall in `inputstream.adaptive`) or remove `inputstream.adaptive` for `.m3u8` (raw ffmpeg demuxer breaks byte-range HLS seeking and can lock hardware decoders).
2. **Search API Empty Responses:**
   - `https://api.cda.pl/video/search` omits the `paginator` key when 0 results are found (`{"data": []}`). Always guard `(response.get('paginator') or {})` and `(response.get('data') or [])` across `ListContent`, `ListFolders`, and `getFolder`.
3. **Kodi Directory Protocol:**
   - Always call `xbmcplugin.endOfDirectory(addon_handle)` on every directory route—including when results or history are empty—otherwise Kodi logs `GetDirectory - Error getting plugin://...`.
   - Non-folder action routes (e.g., `clear_search_history`, `del_search_history`, `clear_watch_history`, `del_watch_history`) use `folder=False, IsPlayable=False` and trigger `xbmc.executebuiltin('Container.Refresh')`.
4. **OAuth Token Refresh:**
   - `getJson(..., auth=True)` automatically refreshes expired tokens via `LogowanieCda()` on HTTP `401`, guarded by the module-level `_refreshing_token` flag. Preserve this guard to prevent infinite recursion when calling `LogowanieCda()`.
5. **Episode Search Expansion (`expand_episode_queries`):**
   - CDA search performs literal/loose token matching rather than synonym resolution.
   - Keep `sNNeMM` prioritized and keep the bare `sNNeMM` fallback (when series title + episode yields 0 hits, e.g., `sg1 10x19` -> `s10e19`) **before** `sezon N odcinek M`—CDA's search matches common words like `sezon`/`odcinek` too broadly and returns unrelated results.
6. **Local History & Python 3 Strings:**
   - `search_history.json` and `watch_history.json` are stored as UTF-8 JSON (`ensure_ascii=False`) inside `DATAPATH` (`addon.getAddonInfo('profile')`). Store clean `str` values (never `bytes`) in history entries.
   - URL-encode search queries with `quote_plus()`.

## Privacy & Hygiene

- **Never commit** `userdata/addon_data/` files, `settings.xml` instances containing credentials, `acc_token` / `refr_token` values, `search_history.json`, `watch_history.json`, local network IPs, or `__pycache__` / `*.pyc` / `*.bak` files.

## Verification & Release Workflow

- **Static checks (always run without leaving `__pycache__` behind):**
  ```bash
  python3 -B -m py_compile main.py serverHTTP.py
  python3 -c "import xml.etree.ElementTree as ET; ET.parse('addon.xml')"
  ```
- **Runtime testing (if connected to a Kodi device over ADB/JSON-RPC):**
  - Test directory routes via Kodi JSON-RPC `Files.GetDirectory`:
    - `plugin://plugin.video.cdapl/`
    - `plugin://plugin.video.cdapl/?mode=search`
    - `plugin://plugin.video.cdapl/?mode=szukaj_query&url=sg1+10x19`
    - `plugin://plugin.video.cdapl/?mode=szukaj_query&url=https%3A%2F%2Fwww.cda.pl%2Fvideo%2F234199727b`
    - `plugin://plugin.video.cdapl/?mode=watch_history`
  - Inspect `kodi.log` for Python `EXCEPTION` / `Traceback` or `GetDirectory - Error`.
- **Creating a release & GitHub Pages deployment:**
  1. Bump `version` in `addon.xml` and prepend release notes in `changelog.txt`.
  2. GitHub Actions (`.github/workflows/kodi-repo.yml`) automatically runs `.github/scripts/build_kodi_repo.py` on every push to `main` and every published GitHub Release, rebuilding `plugin.video.cdapl-<version>.zip`, `repository.jankrl.cdapl-1.0.0.zip`, `addons.xml`, `addons.xml.md5`, and `index.html` and deploying them to GitHub Pages (`https://jankrl.github.io/plugin.video.cdapl/`).
  3. To test the Kodi repo build locally: `python3 -B .github/scripts/build_kodi_repo.py --out /tmp/kodi_site`.
  4. For GitHub Releases, attach `plugin.video.cdapl-<version>.zip` (`gh release create v<version> ...`) containing a single top-level `plugin.video.cdapl/` directory (excluding `.git`, `.github`, `.gitignore`, `__pycache__`, `*.pyc`, `*.bak`, `*.zip`, `site`, `dist`).
