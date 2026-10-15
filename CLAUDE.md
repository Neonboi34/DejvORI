# DejvORI — notatki dla Claude'a

Mod do Hearts of Iron IV (wersja 1.19). Satyra oparta na lore grup znajomych autora. Etap: ultra alfa, rozwijany długoterminowo (planowane 100–300 postaci lore'owych i wiele nowych mechanik).

## Kraje
- **Główne (Polska):**
  - **Dejvonia (DEJ)**: prowadzi ją Dejv, chce podbić wszystkich.
  - **Oritopia (ORI)**: słaba demokracja broniąca wolności przed Dejvonią i CyberEntropią.
  - **Aurelistan (EUR)**: część UE, walczy za granicą o demokrację, ale w środku jest niestabilny przez „Królisia” i rozpad UE.
- **Pozostałe kraje w Polsce**: minor państwa.
- **USA**: wojna domowa (AI Biden vs Trump), start w listopadzie 2028 (`common/on_actions/USA_on_actions.txt`). Watażkowie: `is_USA_civil_war_warlord` w `common/scripted_triggers/USA_civil_war_triggers.txt`.
- **UE**: prowadzi ją Bartek Lin, powoli popada w chaos.
- **CyberEntropia**: cyberpunkowa Rosja (internet + maszyny parowe), prowadzi ją Entropia.
- **Boliwia (BOL)**: tylko do testów, nie jest częścią moda.

## Konwencje
- Autor ma wszystkie DLC i mod jest robiony pod graczy ze wszystkimi DLC. Zabezpieczenia `has_dlc` są opcjonalne.
- `available = { always = no }` w fokusie jest celowe: fokus odblokowuje event.
- Komentarze w kodzie: krótkie i po polsku. Martwego kodu nie usuwać, tylko zakomentować z notką.
- Teksty (lokalizacja) są po angielsku, w satyrycznym tonie lore.
- `descriptor.mod` ma `replace_path` m.in. dla `events`, `common/decisions`, `common/national_focus`, `common/on_actions`. Zawartość gry z tych folderów nie działa.

## Zasady HOI4, o które łatwo się potknąć
- `limit` działa tylko w `if` / `every_*` / `random_*`. W `TAG = { }` i `123 = { }` jest ignorowany.
- Kompanie wsparcia w szablonach muszą mieć `x = 0`.
- Jeziora nie powinny być w liście prowincji stanu, bo psują kapitulację.
- Plik stanu w modzie musi mieć dokładnie tę samą nazwę co w grze, żeby go nadpisać.
- Ideologia w `country_leader` musi być pod-ideologią (np. `despotism`).
- Nazwy idei są wrażliwe na wielkość liter.
- Wagi AI:
  - `ai_will_do` w fokusach i decyzjach,
  - `ai_chance` w opcjach eventów,
  - bez ujemnych `factor`.
- Pliki lokalizacji: UTF-8 z BOM, `*_l_english.yml`, pierwsza linia `l_english:`.
- Źródła prawdy: `Hearts of Iron IV\documentation\*.md` (efekty, triggery, modyfikatory) i hoi4.paradoxwikis.com. CWTools w VS Code daje sporo fałszywych alarmów dla 1.19.

## Narzędzia i miejsca
- Raporty i notatki: `C:\Users\MSI\Documents\ibuki modding\Ibuki uwagi do moda.txt`
- Walidator: `C:\Users\MSI\Documents\ibuki modding\walidator\` (`python -I checks.py`, potem `python -I view.py BŁĄD - group - mod`)
- Kopia zapasowa moda: `C:\Users\MSI\Desktop\CLAUDE NAPRAWIA MODA KURWZDXXD` (bez muzyki)
- Log błędów gry: `Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log`
