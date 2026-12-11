# CuvanjeIgre.py
# Modul za čuvanje i učitavanje stanja igre u JSON formatu, uz proveru ispravnosti.

import copy
import json
import Konstante
from Polje import Polje
from StanjeIgre import StanjeIgre


def napravi_recnik_stanja(stanje):
    # Pretvara objekat StanjeIgre u rečnik formata traženog u zadatku
    paleta = {
        str(i): Konstante.SVE_BOJE[i]
        for i in range(stanje.k)
    }

    # Svako polje u matrici čuva [boja_indeks, vlasnik] (0=neutralno, 1=P1, 2=P2)
    tabla_json = [
        [
            [polje.boja_indeks, polje.vlasnik]
            for polje in red
        ]
        for red in stanje.tabla
    ]

    # Čuvamo i tipove igrača (Čovek / Računar) da se posle učitavanja zna ko igra
    tipovi_json = {
        str(Konstante.P1): stanje.tipovi_igraca.get(Konstante.P1, "Čovek"),
        str(Konstante.P2): stanje.tipovi_igraca.get(Konstante.P2, "Čovek"),
    }

    return {
        "palette": paleta,
        "board": tabla_json,
        "current_player": stanje.na_potezu,
        "player_types": tipovi_json,
    }


def sacuvaj_stanje_u_fajl(stanje, putanja_fajla):
    # Upisuje trenutno stanje igre u JSON datoteku
    podaci = napravi_recnik_stanja(stanje)
    with open(putanja_fajla, "w", encoding="utf-8") as f:
        json.dump(podaci, f, indent=2, ensure_ascii=False)


def ucitaj_stanje_iz_fajla(putanja_fajla, tipovi_igraca=None):
    # Učitava stanje igre iz JSON datoteke i proverava ispravnost svih podataka
    with open(putanja_fajla, "r", encoding="utf-8") as f:
        podaci = json.load(f)

    # 1. Provera osnovnih ključeva u JSON objektu
    if not isinstance(podaci, dict):
        raise ValueError("JSON fajl mora sadržati objekat.")
    for kljuc in ("palette", "board", "current_player"):
        if kljuc not in podaci:
            raise ValueError(f"Nedostaje obavezno polje '{kljuc}'.")

    paleta = podaci["palette"]
    tabla_json = podaci["board"]
    igrac_na_potezu = podaci["current_player"]

    # 2. Provera igrača koji je sledeći na potezu
    if igrac_na_potezu not in (Konstante.P1, Konstante.P2):
        raise ValueError("Vrednost 'current_player' mora biti 1 ili 2.")

    # 3. Provera dimenzije table N i broja boja K
    if not isinstance(tabla_json, list) or len(tabla_json) < Konstante.MIN_N:
        raise ValueError("Tabla nije validna lista redova.")

    n = len(tabla_json)
    if not (Konstante.MIN_N <= n <= Konstante.MAX_N):
        raise ValueError(f"Dimenzija table N={n} je van dozvoljenog opsega.")

    if not isinstance(paleta, dict) or len(paleta) == 0:
        raise ValueError("Paleta boja nije ispravna.")

    k = len(paleta)
    if not (Konstante.MIN_K <= k <= Konstante.MAX_K):
        raise ValueError(f"Broj boja K={k} je van dozvoljenog opsega.")

    # Provera da paleta ima tačno ključeve "0" .. str(k - 1)
    for i in range(k):
        if str(i) not in paleta or not isinstance(paleta[str(i)], str):
            raise ValueError(f"Nedostaje ili je neispravna boja '{i}' u paleti.")

    # 4. Provera svakog polja u matrici i formiranje matrice objekata Polje
    tabla_polja = []
    for r in range(n):
        red = tabla_json[r]
        if not isinstance(red, list) or len(red) != n:
            raise ValueError(f"Red {r} nema ispravnu dužinu {n}.")

        red_polja = []
        for c in range(n):
            celija = red[c]
            if not isinstance(celija, list) or len(celija) != 2:
                raise ValueError(f"Polje ({r}, {c}) mora imati format [boja, vlasnik].")

            boja_idx, vlasnik = celija[0], celija[1]
            if not isinstance(boja_idx, int) or isinstance(boja_idx, bool) or not (0 <= boja_idx < k):
                raise ValueError(f"Neispravna boja {boja_idx} na polju ({r}, {c}).")

            if vlasnik not in (Konstante.NEUTRALNO, Konstante.P1, Konstante.P2):
                raise ValueError(f"Neispravan vlasnik {vlasnik} na polju ({r}, {c}).")

            red_polja.append(Polje(r, c, boja_idx, vlasnik))

        tabla_polja.append(red_polja)
  #  Ako JSON sadrži sačuvane tipove igrača, koristimo njih; inače prosleđene ili podrazumevane
    ucitani_tipovi = {}
    if isinstance(podaci.get("player_types"), dict):
        for igrac_id in (Konstante.P1, Konstante.P2):
            vrednost = podaci["player_types"].get(str(igrac_id))
            if vrednost in ("Čovek", "Računar"):
                ucitani_tipovi[igrac_id] = vrednost

    if len(ucitani_tipovi) == 2:
        konacni_tipovi = ucitani_tipovi
    elif tipovi_igraca is not None:
        konacni_tipovi = dict(tipovi_igraca)
    else:
        konacni_tipovi = {Konstante.P1: "Čovek", Konstante.P2: "Čovek"}

    return StanjeIgre(n, k, tabla_polja, igrac_na_potezu, konacni_tipovi)
    # Koristimo prosleđene uloge iz stare igre ako postoje; inače podrazumevano Čovek vs Čovek
   


def kloniraj_stanje(stanje):
    # Pravi nezavisnu duboku kopiju stanja igre kako se original ne bi menjao
    return copy.deepcopy(stanje)