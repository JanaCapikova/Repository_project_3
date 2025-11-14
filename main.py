import csv
import sys
import time
import requests
from bs4 import BeautifulSoup


def zkontroluj_argumenty():
    """Kontrola, jestli uživatel zadal validní argumenty."""
    if len(sys.argv) != 3:
        print("CHYBA: Musíš zadat 2 vstupy!")
        sys.exit(1)
    url = sys.argv[1]
    soubor = sys.argv[2]
    if not url.startswith("http") or "volby.cz" not in url:
        print("CHYBA: URL musí být z webu volby.cz")
        sys.exit(1)
    if not soubor.endswith(".csv"):
        print("CHYBA: Výstupní soubor musí končit na .csv")
        sys.exit(1)

def stahni_stranku(url):
    """Stáhne HTML web stranku"""
    hlavicky = {"User-Agent": "Mozilla/5.0"}
    odpoved = requests.get(url, headers=hlavicky, timeout=30)
    odpoved.raise_for_status()
    soup = BeautifulSoup(odpoved.text, "html.parser")
    return soup

def prevod_na_cislo(text):
    """Převod textu na číslo = odstraní mezery a speciální znaky"""
    if not text:
        return 0
    cisty_text = text.replace("\xa0", "").replace(" ", "").replace(",", "")
    if cisty_text.isdigit():
        return int(cisty_text)
    return 0

def vytvor_celou_url(zakladni_url, odkaz):
    """Vytvoří URL adresu z částečného odkazu"""
    if odkaz.startswith("http"):
        return odkaz
    pozice = zakladni_url.find("://")
    if pozice != -1:
        dalsi_pozice = zakladni_url.find("/", pozice + 3)
        koren = zakladni_url if dalsi_pozice == -1 else zakladni_url[:dalsi_pozice]
    else:
        koren = zakladni_url
    if odkaz.startswith("/"):
        return koren + odkaz
    posledni_lomitko = zakladni_url.rfind("/")
    adresar = zakladni_url if posledni_lomitko == -1 else zakladni_url[:posledni_lomitko + 1]
    return adresar + odkaz

def ziskej_seznam_obci(url):
    """Získá seznam všech obcí z hlavní stránky."""
    soup = stahni_stranku(url)
    seznam_obci = []
    tabulky = soup.find_all("table")
    for tabulka in tabulky:
        radky = tabulka.find_all("tr")
        for radek in radky:
            bunky = radek.find_all("td")
            if len(bunky) < 2:
                continue
            odkaz = bunky[0].find("a")
            if not odkaz or not odkaz.get("href"):
                continue
            text_bunky = bunky[0].get_text(strip=True)
            kod_obce = ""
            for znak in text_bunky:
                if znak.isdigit():
                    kod_obce = kod_obce + znak
            nazev_obce = bunky[1].get_text(strip=True).replace("\xa0", " ")
            url_obce = vytvor_celou_url(url, odkaz["href"])
            if kod_obce and nazev_obce:
                obec = {"kod": kod_obce, "nazev": nazev_obce, "url": url_obce}
                seznam_obci.append(obec)
    if len(seznam_obci) == 0:
        print("CHYBA: Na stránce nejsou žádné obce!")
        sys.exit(1)
    return seznam_obci

def ziskej_data_obce(url, kod, nazev):
    """Získá detailních dat o hlasování v jedné dané obci."""
    soup = stahni_stranku(url)
    volici = 0
    obalky = 0
    platne_hlasy = 0
    tabulky = soup.find_all("table")
    for tabulka in tabulky:
        text_tabulky = tabulka.get_text(" ", strip=True)
        if "Voliči v seznamu" not in text_tabulky or "Vydané obálky" not in text_tabulky:
            continue
        bunky = tabulka.find_all("td")
        seznam_textu = []
        for bunka in bunky:
            seznam_textu.append(bunka.get_text(strip=True))
        for i in range(len(seznam_textu)):
            text = seznam_textu[i]
            if "Voliči" in text:
                for j in range(i + 1, i + 4):
                    if j < len(seznam_textu):
                        cislo = prevod_na_cislo(seznam_textu[j])
                        if cislo > 0:
                            volici = max(volici, cislo)
                            break
            if "Vydané" in text:
                for j in range(i + 1, i + 4):
                    if j < len(seznam_textu):
                        cislo = prevod_na_cislo(seznam_textu[j])
                        if cislo > 0:
                            obalky = max(obalky, cislo)
                            break
            if "Platné" in text:
                for j in range(i + 1, i + 4):
                    if j < len(seznam_textu):
                        cislo = prevod_na_cislo(seznam_textu[j])
                        if cislo > 0:
                            platne_hlasy = max(platne_hlasy, cislo)
                            break
    hlasy_stran = {}
    for tabulka in tabulky:
        radky = tabulka.find_all("tr")
        for radek in radky:
            bunky = radek.find_all("td")
            if len(bunky) < 2:
                continue
            nazev_strany = bunky[0].get_text(strip=True)
            pocet_hlasu = prevod_na_cislo(bunky[-1].get_text(strip=True))
            ma_pismena = False
            for znak in nazev_strany:
                if znak.isalpha():
                    ma_pismena = True
                    break
            if nazev_strany and ma_pismena:
                hlasy_stran[nazev_strany] = pocet_hlasu
    if len(hlasy_stran) == 0:
        print(f"CHYBA: Pro obec {nazev} nejsou data!")
        return None
    vysledek = {
        "kod": kod, "nazev": nazev, "volici": volici,
        "obalky": obalky, "platne_hlasy": platne_hlasy, "strany": hlasy_stran
    }
    return vysledek

def uloz_do_csv(nazev_souboru, data):
    """Uloží všechna data do CSV filu."""
    if not data:
        return
    vsechny_strany = []
    for obec in data:
        for strana in obec["strany"].keys():
            if strana not in vsechny_strany:
                vsechny_strany.append(strana)
    with open(nazev_souboru, "w", newline="", encoding="utf-8") as soubor:
        zapisovac = csv.writer(soubor)
        zapisovac.writerow(["code", "location", "registered", "envelopes", "valid"] + vsechny_strany)
        for obec in data:
            radek = [obec["kod"], obec["nazev"], obec["volici"], obec["obalky"], obec["platne_hlasy"]]
            for strana in vsechny_strany:
                radek.append(obec["strany"].get(strana, 0))
            zapisovac.writerow(radek)

def hlavni_program():
    """Hlavní funkce, která řídí celý program."""
    zkontroluj_argumenty()
    url, vystupni_soubor = sys.argv[1], sys.argv[2]
    print(f"Stahuje se seznam obcí z: {url}")
    obce = ziskej_seznam_obci(url)
    print(f"Nalezeno počet obcí: {len(obce)}\n")
    vysledky = []
    for i, obec in enumerate(obce):
        try:
            print(f"[{i+1}/{len(obce)}] {obec['kod']} {obec['nazev']} ...", end="", flush=True)
            data_obce = ziskej_data_obce(obec["url"], obec["kod"], obec["nazev"])
            if data_obce:
                vysledky.append(data_obce)
                print("OK")
            else:
                print("ERROR")
            time.sleep(0.2)
        except Exception as chyba:
            print(f" CHYBA : {chyba}")
    if not vysledky:
        print("\nNepodařilo se získat žádná data.")
        sys.exit(2)
    uloz_do_csv(vystupni_soubor, vysledky)
    print(f"\nData uložena v souboru: {vystupni_soubor}")

if __name__ == "__main__":
    hlavni_program()
