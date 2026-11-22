# KontrolerIgre.py
import Konstante
import LogikaIgre
from UI import TerritoryDuelUI


class KontrolerIgre:
   #Povezuje UI i LogikaIgre: validira unos, pokreće igru i obrađuje poteze.

    def __init__(self, prozor):
        self.stanje = None
        self.poslednji_potez = None
        # Poslednji potez pamti boju koju odaberem i posle proverava da li je boja validna
        self.ui = TerritoryDuelUI(prozor, self)
        self.pokreni_novu_igru()

    def validiraj_pocetne_parametre(self):
        #Validira N, K i konfiguraciju igrača iz UI-ja.
        raw_n, raw_k = self.ui.procitaj_vrednosti_unosa()
        try:
            n = int(raw_n)
            k = int(raw_k)
        except ValueError:
            self.ui.prikazi_gresku("Greška pri unosu", "N i K moraju biti celi brojevi!")
            return None

        if not (Konstante.MIN_N <= n <= Konstante.MAX_N):
            self.ui.prikazi_gresku(
                "Greška pri unosu",
                f"Dimenzija N mora biti između {Konstante.MIN_N} i {Konstante.MAX_N}.",
            )
            return None

        if not (Konstante.MIN_K <= k <= Konstante.MAX_K):
            self.ui.prikazi_gresku(
                "Greška pri unosu",
                f"Broj boja K mora biti između {Konstante.MIN_K} i {Konstante.MAX_K}.",
            )
            return None

        prvi_igrac = self.ui.vrati_izabranog_prvog_igraca()
        drugi_igrac = Konstante.P2 if prvi_igrac == Konstante.P1 else Konstante.P1

        tip_prvog = self.ui.vrati_izabrani_tip_prvog_igraca()
        tip_drugog = "Računar" if tip_prvog == "Čovek" else "Čovek"

        tipovi_igraca = {
            prvi_igrac: tip_prvog,
            drugi_igrac: tip_drugog,
        }

        return n, k, prvi_igrac, tipovi_igraca

    def pokreni_novu_igru(self):
        #Pokreće novu partiju na osnovu validiranih parametara.
        parametri = self.validiraj_pocetne_parametre()
        if not parametri:
            return

        n, k, prvi_igrac, tipovi_igraca = parametri
        self.poslednji_potez = None
        self.stanje = LogikaIgre.kreiraj_pocetno_stanje(n, k, prvi_igrac, tipovi_igraca)
        self.osvezi_prikaz()

    def _preuzmi_ulaz_poteza(self, trenutni_igrac, izabrana_boja):
        #Proverava da li je trenutni igrač na potezu ljudski igrač.
        if not self.stanje:
            return None
        tipovi = getattr(self.stanje, "tipovi_igraca", None) or {}
        if tipovi.get(trenutni_igrac, "Čovek") != "Čovek":
            return None
        return izabrana_boja

    def validiraj_potez(self, izabrana_boja):
        #Proverava da li je izabrana boja dozvoljen potez u trenutnom stanju.
        if izabrana_boja is None or self.stanje is None:
            return False
        return LogikaIgre.proveri_ispravnost_poteza(self.stanje, izabrana_boja)

    def obradi_klik_na_boju(self, izabrana_boja):
        #Obrađuje klik igrača na dugme određene boje u paleti.
        if not self.stanje:
            return

        kraj, _, _ = LogikaIgre.proveri_kraj_igre(self.stanje)
        if kraj:
            return

        potez = self._preuzmi_ulaz_poteza(self.stanje.na_potezu, izabrana_boja)
        if potez is None:
            return

        if self.validiraj_potez(potez):
            primenjen = LogikaIgre.primeni_potez(self.stanje, potez)
            if primenjen:
                self.poslednji_potez = potez
                self.osvezi_prikaz()
                kraj_posle, _, razlog = LogikaIgre.proveri_kraj_igre(self.stanje)
                if kraj_posle:
                    self.ui.prikazi_poruku_statusa(f"KRAJ IGRE! {razlog}", "red")
                else:
                    sledeci = "P1" if self.stanje.na_potezu == Konstante.P1 else "P2"
                    self.ui.prikazi_poruku_statusa(
                        f"Odigrana boja #{potez}. Na potezu je {sledeci}.",
                        "green",
                    )
        else:
            self.ui.prikazi_poruku_statusa(
                f"NEISPRAVAN potez! Boja #{potez} nije dozvoljena (označena sa ✕).",
                "red",
            )

    def prebaci_na_sledeceg_igraca(self):
        #Ručno prebacuje potez na drugog igrača inace ne bi bilo potrebno ali ako jos ne implementiramo igru racunara moram da ga preskocim nekako
        if not self.stanje:
            return
        self.stanje.na_potezu = (
            Konstante.P2 if self.stanje.na_potezu == Konstante.P1 else Konstante.P1
        )
        self.poslednji_potez = None
        self.osvezi_prikaz()

    def osvezi_prikaz(self):
        #Prikazuje trenutno stanje igre u UI-ju."
        if not self.stanje:
            return

        dozvoljeni_potezi = LogikaIgre.odredi_dozvoljene_poteze(self.stanje)
        broj_p1 = LogikaIgre.izracunaj_velicinu_regiona(self.stanje, Konstante.P1)
        broj_p2 = LogikaIgre.izracunaj_velicinu_regiona(self.stanje, Konstante.P2)
        kraj, _, razlog = LogikaIgre.proveri_kraj_igre(self.stanje)

        self.ui.iscrtaj_tablu(
            stanje=self.stanje,
            dozvoljeni_potezi=dozvoljeni_potezi,
            broj_p1=broj_p1,
            broj_p2=broj_p2,
            kraj=kraj,
            razlog=razlog,
            poslednji_potez=self.poslednji_potez,
        )