# Elections Scraper volby 2017- autor: Jana Capikova

## Co je výsledkem
Skeipt stáhne výsledky voleb do Poslanecké sněmovny z roku 2017, z webu volby.cz a uloží je do CSV souboru.

## Instalace
Nejprve je potřeba nainstalovat knihovny

pip install -r requirements.txt

## Jak spustit skript
Skript má 2 vstupy: - URL adresa a název výstupního souboru.

python main.py "URL" "nazev_souboru.csv"

### Příklad
Příklad pro okres Benešov:

python main.py "https://volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=2&xnumnuts=2102" "vysledky_benesov.csv"

## Co je výstupem
Během stahování skript vypisuje progress:

Stahuji seznam obcí z: https://volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=2&xnumnuts=2102
Nalezeno obcí: 87

[1/87] 529303 Benešov ... OK
[2/87] 529311 Bernartice ... OK
[3/87] 529320 Bílkovice ... OK
apod...
Hotovo! Data uložena do: vysledky_benesov.csv

## Výstup
CSV soubor má tyto sloupce:

- `code` - kód obce
- `location` - název obce
- `registered` - kolik je registrovaných voličů
- `envelopes` - kolik bylo vydaných obálek
- `valid` - počet platných hlasů
- plus sloupce pro každou politickou stranu s počtem hlasů


