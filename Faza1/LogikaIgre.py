from collections import deque
import random
import copy
import Konstante
from Polje import Polje
from StanjeIgre import StanjeIgre


def kreiraj_pocetno_stanje(n, k, prvi_igrac=Konstante.P1, tipovi_igraca=None):
    """Kreira početnu tablu i inicijalizuje početne regione oba igrača preko BFS-a."""
    tabla = []
    for r in range(n):
        red_polja = []
        for c in range(n):
            nasumicna_boja = random.randint(0, k - 1)
            red_polja.append(Polje(r, c, nasumicna_boja, Konstante.NEUTRALNO))
        tabla.append(red_polja)

    # P1 i P2 ne smeju da imaju istu početnu boju
    boja_p1 = tabla[0][0].boja_indeks
    if tabla[n - 1][n - 1].boja_indeks == boja_p1:
        tabla[n - 1][n - 1].boja_indeks = (boja_p1 + 1) % k
    boja_p2 = tabla[n - 1][n - 1].boja_indeks

    # Inicijalizujemo početne regione (sva povezana polja iste boje od početnog ugla)
    _inicijalizuj_region(tabla, n, 0, 0, boja_p1, Konstante.P1)
    _inicijalizuj_region(tabla, n, n - 1, n - 1, boja_p2, Konstante.P2)

    return StanjeIgre(n, k, tabla, prvi_igrac, tipovi_igraca)
    """ 
    # asistent kaze da nije potrebno da sada pravimo ograničenje za boje tako da uvek počnemo sa jednim poljem već kome se posreći, posreći se
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr1, nc1 = 0 + dr, 0 + dc
        if 0 <= nr1 < n and 0 <= nc1 < n and tabla[nr1][nc1].boja_indeks == boja_p1:
            tabla[nr1][nc1].boja_indeks = (boja_p1 + 1) % k

        nr2, nc2 = (n - 1) + dr, (n - 1) + dc
        if 0 <= nr2 < n and 0 <= nc2 < n and tabla[nr2][nc2].boja_indeks == boja_p2:
            tabla[nr2][nc2].boja_indeks = (boja_p2 + 1) % k
     """

def generisi_naredna_stanja(stanje):
    """
    Za svaku dozvoljenu boju u trenutnom stanju formira novo stanje igre.
    Vraća listu torki: (izabrana_boja, novo_stanje).
    """
    naredna_stanja = []
    dozvoljene_boje = odredi_dozvoljene_poteze(stanje)

    for boja in dozvoljene_boje:
        # Kopiramo stanje da ne bismo pokvarili postojeće stanje igre
        novo_stanje = copy.deepcopy(stanje)
        if primeni_potez(novo_stanje, boja):
            naredna_stanja.append((boja, novo_stanje))

    return naredna_stanja
def _inicijalizuj_region(tabla, n, start_r, start_c, ciljna_boja, vlasnik):
    #Proširuje početni region igrača na sva povezana susedna polja iste početne boje.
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
    #Vraća indeks boje koju trenutno ima region zadatog igrača.
    if igrac == Konstante.P1:
        return stanje.tabla[0][0].boja_indeks
    return stanje.tabla[stanje.n - 1][stanje.n - 1].boja_indeks


def odredi_dozvoljene_poteze(stanje):
  
 # Vraća listu indeksa boja kojima igrač na potezu osvaja bar jedno novo polje   ili može da preuzme protivnički region.
   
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
                        if (
                            sused.vlasnik == Konstante.NEUTRALNO
                            and sused.boja_indeks != moja_boja
                        ):
                            dozvoljene_boje.add(sused.boja_indeks)
                        elif (
                            sused.vlasnik == protivnik
                            and protivnikova_boja != moja_boja
                        ):
                            dozvoljene_boje.add(protivnikova_boja)

    return sorted(list(dozvoljene_boje))


def proveri_ispravnost_poteza(stanje, izabrana_boja):
    #Proverava da li je unos poteza (indeks boje) ispravan za trenutno stanje.
    if not (0 <= izabrana_boja < stanje.k):
        return False
    return izabrana_boja in odredi_dozvoljene_poteze(stanje)


def izracunaj_velicinu_regiona(stanje, igrac):
    #Broji koliko polja na tabli pripada zadatom igraču
    brojac = 0
    for red in stanje.tabla:
        for polje in red:
            if polje.vlasnik == igrac:
                brojac += 1
    return brojac


def proveri_kraj_igre(stanje):
    """
    Proverava da li je kraj igre:
    1. Jedan igrač je preuzeo sva polja protivničkog regiona (protivnik ima 0 polja).
    2. Igrač na potezu nema nijedan dozvoljen potez.
    Vraća torku: (kraj_je: bool, pobednik: int ili None, razlog: str)
    """
    broj_p1 = izracunaj_velicinu_regiona(stanje, Konstante.P1)
    broj_p2 = izracunaj_velicinu_regiona(stanje, Konstante.P2)

    if broj_p2 == 0:
        return True, Konstante.P1, "P1 je preuzeo ceo region igrača P2!"
    if broj_p1 == 0:
        return True, Konstante.P2, "P2 je preuzeo ceo region igrača P1!"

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
    """
    Primenjuje dozvoljeni potez nad stanjem igre:
    1. Boji sva postojeća polja igrača na potezu u izabranu boju.
    2. Preko BFS-a osvaja sva povezana susedna polja te boje (neutralna ili protivnička).
    3. Ako igra nije završena, menja igrača na potezu.
    Vraća True ako je potez uspešno primenjen, inače False.
    """
    if not proveri_ispravnost_poteza(stanje, izabrana_boja):
        return False

    igrac = stanje.na_potezu
    n = stanje.n
    red_cekanja = deque()
    poseceno = set()

    # Sva postojeća polja igrača dobijaju novu boju i ulaze u BFS red
    for r in range(n):
        for c in range(n):
            if stanje.tabla[r][c].vlasnik == igrac:
                stanje.tabla[r][c].boja_indeks = izabrana_boja
                red_cekanja.append((r, c))
                poseceno.add((r, c))

    # Širimo region na susedna polja iste izabrane boje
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

    # Prebacujemo potez na drugog igrača ako igra još traje
    kraj, _, _ = proveri_kraj_igre(stanje)
    if not kraj:
        stanje.na_potezu = (
            Konstante.P2 if igrac == Konstante.P1 else Konstante.P1
        )

    return True