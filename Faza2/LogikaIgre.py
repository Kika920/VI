# LogikaIgre.py
# Pravila igre, generisanje početnog stanja, dozvoljeni potezi, operator promene stanja i kraj igre.

from collections import deque
import random
import copy
import Konstante
from Polje import Polje
from StanjeIgre import StanjeIgre


def kreiraj_pocetno_stanje(n, k, prvi_igrac=Konstante.P1, tipovi_igraca=None):
    # Kreira nasumičnu tablu N x N i inicijalizuje početne regione igrača P1 i P2 preko BFS-a
    tabla = []
    for r in range(n):
        red_polja = []
        for c in range(n):
            nasumicna_boja = random.randint(0, k - 1)
            red_polja.append(Polje(r, c, nasumicna_boja, Konstante.NEUTRALNO))
        tabla.append(red_polja)

    # P1 i P2 ne smeju da imaju istu početnu boju na početku
    boja_p1 = tabla[0][0].boja_indeks
    if tabla[n - 1][n - 1].boja_indeks == boja_p1:
        tabla[n - 1][n - 1].boja_indeks = (boja_p1 + 1) % k
    boja_p2 = tabla[n - 1][n - 1].boja_indeks

    # Širimo početne regione na sva povezana neutralna polja iste boje od početnih uglova
    _inicijalizuj_region(tabla, n, 0, 0, boja_p1, Konstante.P1)
    _inicijalizuj_region(tabla, n, n - 1, n - 1, boja_p2, Konstante.P2)

    return StanjeIgre(n, k, tabla, prvi_igrac, tipovi_igraca)


def _inicijalizuj_region(tabla, n, start_r, start_c, ciljna_boja, vlasnik):
    # Proširuje početni region igrača preko BFS-a na povezana neutralna polja iste boje
    red_cekanja = deque([(start_r, start_c)])
    poseceno = {(start_r, start_c)}

    while red_cekanja:
        r, c = red_cekanja.popleft()
        tabla[r][c].vlasnik = vlasnik

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in poseceno:
                if (
                    tabla[nr][nc].boja_indeks == ciljna_boja
                    and tabla[nr][nc].vlasnik == Konstante.NEUTRALNO
                ):
                    poseceno.add((nr, nc))
                    red_cekanja.append((nr, nc))


def vrati_trenutnu_boju_igraca(stanje, igrac):
    # Vraća trenutnu boju regiona igrača tako što pronađe prvo njegovo polje na tabli
    for r in range(stanje.n):
        for c in range(stanje.n):
            if stanje.tabla[r][c].vlasnik == igrac:
                return stanje.tabla[r][c].boja_indeks

    # Rezervna opcija ako igrač trenutno nema nijedno polje
    if igrac == Konstante.P1:
        return stanje.tabla[0][0].boja_indeks
    return stanje.tabla[stanje.n - 1][stanje.n - 1].boja_indeks


def odredi_dozvoljene_poteze(stanje):
    # Određuje sve dozvoljene boje za igrača na potezu (neutralni susedi nove boje ili boja susednog protivnika)
    igrac = stanje.na_potezu
    protivnik = Konstante.P2 if igrac == Konstante.P1 else Konstante.P1

    moja_boja = vrati_trenutnu_boju_igraca(stanje, igrac)
    protivnikova_boja = vrati_trenutnu_boju_igraca(stanje, protivnik)

    dozvoljene_boje = set()
    n = stanje.n

    for r in range(n):
        for c in range(n):
            if stanje.tabla[r][c].vlasnik == igrac:
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n:
                        sused = stanje.tabla[nr][nc]
                        # Neutralno polje druge boje može se osvojiti izborom te boje
                        if (
                            sused.vlasnik == Konstante.NEUTRALNO
                            and sused.boja_indeks != moja_boja
                        ):
                            dozvoljene_boje.add(sused.boja_indeks)
                        # Ako se regioni dodiruju, izbor trenutne boje protivnika omogućava preuzimanje
                        elif (
                            sused.vlasnik == protivnik
                            and protivnikova_boja != moja_boja
                        ):
                            dozvoljene_boje.add(protivnikova_boja)

    return sorted(list(dozvoljene_boje))


def proveri_valjanost_poteza(stanje, izabrana_boja):
    # Proverava da li je izabrana boja valjan (dozvoljen) potez za trenutno stanje igre
    if not isinstance(izabrana_boja, int) or isinstance(izabrana_boja, bool):
        return False
    if not (0 <= izabrana_boja < stanje.k):
        return False
    return izabrana_boja in odredi_dozvoljene_poteze(stanje)


# Zadržan naziv radi kompatibilnosti sa postojećim pozivima u kontroleru
def proveri_ispravnost_poteza(stanje, izabrana_boja):
    return proveri_valjanost_poteza(stanje, izabrana_boja)


def izracunaj_velicinu_regiona(stanje, igrac):
    # Broji koliko polja na tabli trenutno pripada zadatom igraču
    brojac = 0
    for red in stanje.tabla:
        for polje in red:
            if polje.vlasnik == igrac:
                brojac += 1
    return brojac


def proveri_kraj_igre(stanje):
    # Proverava da li je protivnik potpuno osvojen ili igrač na potezu nema nijedan dozvoljen potez
    broj_p1 = izracunaj_velicinu_regiona(stanje, Konstante.P1)
    broj_p2 = izracunaj_velicinu_regiona(stanje, Konstante.P2)

    # Ako jedan igrač nema nijedno polje, drugi je preuzeo ceo njegov region i pobedio
    if broj_p2 == 0:
        return True, Konstante.P1, "P1 je preuzeo ceo region igrača P2 i pobedio!"
    if broj_p1 == 0:
        return True, Konstante.P2, "P2 je preuzeo ceo region igrača P1 i pobedio!"

    # Ako igrač na potezu nema dozvoljen potez, pobeđuje igrač sa većim regionom
    dozvoljeni = odredi_dozvoljene_poteze(stanje)
    if len(dozvoljeni) == 0:
        if broj_p1 > broj_p2:
            pobednik = Konstante.P1
            tekst = f"Nema dozvoljenih poteza. Pobednik je P1 ({broj_p1} : {broj_p2})."
        elif broj_p2 > broj_p1:
            pobednik = Konstante.P2
            tekst = f"Nema dozvoljenih poteza. Pobednik je P2 ({broj_p2} : {broj_p1})."
        else:
            pobednik = Konstante.NEUTRALNO
            tekst = f"Nema dozvoljenih poteza. Nerešeno ({broj_p1} : {broj_p2})!"
        return True, pobednik, tekst

    return False, None, ""


def primeni_potez(stanje, izabrana_boja):
    # Menja boju svih polja regiona igrača, BFS-om osvaja povezana polja izabrane boje i menja potez
    if not proveri_valjanost_poteza(stanje, izabrana_boja):
        return False

    igrac = stanje.na_potezu
    n = stanje.n
    red_cekanja = deque()
    poseceno = set()

    # Sva polja postojećeg regiona igrača dobijaju novu boju i ulaze u BFS red
    for r in range(n):
        for c in range(n):
            if stanje.tabla[r][c].vlasnik == igrac:
                stanje.tabla[r][c].boja_indeks = izabrana_boja
                red_cekanja.append((r, c))
                poseceno.add((r, c))

    # Širimo region na susedna polja iste izabrane boje (neutralna i protivnička)
    while red_cekanja:
        r, c = red_cekanja.popleft()
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in poseceno:
                sused = stanje.tabla[nr][nc]
                if sused.boja_indeks == izabrana_boja and sused.vlasnik != igrac:
                    sused.vlasnik = igrac
                    poseceno.add((nr, nc))
                    red_cekanja.append((nr, nc))

    stanje.istorija_poteza.append((igrac, izabrana_boja))

    # Ako igra nije završena, prebacujemo potez na drugog igrača
    kraj, _, _ = proveri_kraj_igre(stanje)
    if not kraj:
        stanje.na_potezu = (
            Konstante.P2 if igrac == Konstante.P1 else Konstante.P1
        )

    return True


def formiraj_sva_naredna_stanja(stanje):
    # Formira listu svih mogućih narednih stanja (boja, novo_stanje) za svaku dozvoljenu boju
    naredna_stanja = []
    dozvoljene_boje = odredi_dozvoljene_poteze(stanje)

    for boja in dozvoljene_boje:
        novo_stanje = copy.deepcopy(stanje)
        if primeni_potez(novo_stanje, boja):
            naredna_stanja.append((boja, novo_stanje))

    return naredna_stanja


# Zadržan naziv radi kompatibilnosti sa trećom fazom / ranijim pozivima
def generisi_naredna_stanja(stanje):
    return formiraj_sva_naredna_stanja(stanje)