# KontrolerIgre.py
# Glavni kontroler koji povezuje logiku igre, čuvanje/učitavanje i korisnički interfejs.

from tkinter import filedialog
import Konstante
import LogikaIgre
from UI import UI
from PocetniProzor import PocetniProzor
import CuvanjeIgre


class KontrolerIgre:

    def __init__(self, prozor):
        self.prozor = prozor
        self.stanje = None
        self.poslednji_potez = None
        self.pocetni_prozor = None
        self.poslednji_unos = None  # pamti poslednje unete parametre za sledeće otvaranje

        # Čuva tačne tipove (Čovek / Računar) za P1 i P2 iz tekuće/prethodne partije.
        # Ne menja se pri otvaranju početnog prozora niti pri učitavanju — samo pri pokretanju nove igre.
        self.zapamceni_tipovi_igraca = {
            Konstante.P1: "Čovek",
            Konstante.P2: "Računar",
        }

        self.ui = UI(prozor, self)
        self.prozor.withdraw()
        self.otvori_pocetni_prozor()

    def pokreni_igru(self, n, k, prvi_igrac, tipovi_igraca):
        # Pamtimo tipove igrača za ovu partiju kako bi ostali isti i posle učitavanja
        if tipovi_igraca:
            self.zapamceni_tipovi_igraca = dict(tipovi_igraca)

        self.poslednji_potez = None
        self.stanje = LogikaIgre.kreiraj_pocetno_stanje(
            n, k, prvi_igrac, dict(self.zapamceni_tipovi_igraca)
        )
        self.osvezi_prikaz()

    def otvori_pocetni_prozor(self):
        # Otvara prozor za podešavanje nove igre ili ga podiže ako je već otvoren
        if self.pocetni_prozor is not None:
            self.pocetni_prozor.podigni()
            return
        self.pocetni_prozor = PocetniProzor(self.prozor, self, self.poslednji_unos)

    def zatvori_pocetni_prozor(self):
        # Zatvara početni prozor, a ako igra nije pokrenuta gasi celu aplikaciju
        if self.pocetni_prozor is not None:
            self.pocetni_prozor.zatvori()
            self.pocetni_prozor = None
        if self.stanje is None:
            self.prozor.destroy()

    def potvrdi_pocetne_parametre(self):
        # Validira N, K i konfiguraciju igrača iz početnog prozora i pokreće NOVU igru
        dijalog = self.pocetni_prozor
        if dijalog is None:
            return

        raw_n, raw_k = dijalog.procitaj_vrednosti_unosa()
        try:
            n = int(raw_n)
            k = int(raw_k)
        except ValueError:
            dijalog.prikazi_gresku("Greška pri unosu", "N i K moraju biti celi brojevi!")
            return

        if not (Konstante.MIN_N <= n <= Konstante.MAX_N):
            dijalog.prikazi_gresku(
                "Greška pri unosu",
                f"Dimenzija N mora biti između {Konstante.MIN_N} i {Konstante.MAX_N}.",
            )
            return

        if not (Konstante.MIN_K <= k <= Konstante.MAX_K):
            dijalog.prikazi_gresku(
                "Greška pri unosu",
                f"Broj boja K mora biti između {Konstante.MIN_K} i {Konstante.MAX_K}.",
            )
            return

        prvi_igrac = dijalog.vrati_izabranog_prvog_igraca()
        drugi_igrac = Konstante.P2 if prvi_igrac == Konstante.P1 else Konstante.P1

        tip_prvog = dijalog.vrati_izabrani_tip_prvog_igraca()
        tip_drugog = "Računar" if tip_prvog == "Čovek" else "Čovek"

        tipovi_igraca = {prvi_igrac: tip_prvog, drugi_igrac: tip_drugog}
        self.poslednji_unos = {"n": str(n), "k": str(k), "tip": tip_prvog, "prvi": prvi_igrac}

        dijalog.zatvori()
        self.pocetni_prozor = None
        self.prozor.deiconify()
        self.pokreni_igru(n, k, prvi_igrac, tipovi_igraca)

    def _preuzmi_ulaz_poteza(self, trenutni_igrac, izabrana_boja):
        # Proverava da li je igrač na potezu ljudski igrač (Čovek)
        if not self.stanje:
            return None
        tipovi = getattr(self.stanje, "tipovi_igraca", None) or {}
        if tipovi.get(trenutni_igrac, "Čovek") != "Čovek":
            return None
        return izabrana_boja

    def validiraj_potez(self, izabrana_boja):
        # Proverava da li je izabrana boja dozvoljena u trenutnom stanju
        if izabrana_boja is None or self.stanje is None:
            return False
        return LogikaIgre.proveri_ispravnost_poteza(self.stanje, izabrana_boja)

    def obradi_klik_na_boju(self, izabrana_boja):
        # Obrađuje klik igrača na dugme određene boje u donjoj paleti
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
        # Ručno prebacuje potez na drugog igrača (korisno dok logika računara nije implementirana)
        if not self.stanje:
            return
        self.stanje.na_potezu = (
            Konstante.P2 if self.stanje.na_potezu == Konstante.P1 else Konstante.P1
        )
        self.poslednji_potez = None
        self.osvezi_prikaz()

    def osvezi_prikaz(self):
        # Izračunava podatke o stanju i traži od UI-ja da ponovo iscta tablu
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

    def sacuvaj_igru(self):
        # Pre nego što sačuvamo u JSON, osvežavamo zapamćene tipove igrača iz tekućeg stanja
        if self.stanje is not None and getattr(self.stanje, "tipovi_igraca", None):
            self.zapamceni_tipovi_igraca = dict(self.stanje.tipovi_igraca)

        if not self.stanje:
            self.ui.prikazi_gresku("Greška", "Nema aktivnog stanja igre za čuvanje.")
            return

        putanja = filedialog.asksaveasfilename(
            title="Sačuvaj stanje igre",
            defaultextension=".json",
            filetypes=[("JSON fajlovi", "*.json"), ("Svi fajlovi", "*.*")],
        )
        if not putanja:
            return

        try:
            CuvanjeIgre.sacuvaj_stanje_u_fajl(self.stanje, putanja)
            self.ui.prikazi_poruku_statusa("Stanje igre je uspešno sačuvano.", "green")
        except Exception as greska:
            self.ui.prikazi_gresku("Greška pri čuvanju", str(greska))

    def ucitaj_igru(self):
        # Učitava sačuvano stanje iz JSON fajla i vraća tačno iste tipove (Čovek/Računar) iz prethodne igre
        putanja = filedialog.askopenfilename(
            title="Učitaj stanje igre",
            filetypes=[("JSON fajlovi", "*.json"), ("Svi fajlovi", "*.*")],
        )
        if not putanja:
            return

        # Ako trenutno postoji igra, uzimamo njene tipove; inače koristimo zapamćene iz prethodne igre
        if self.stanje is not None and getattr(self.stanje, "tipovi_igraca", None):
            tipovi_za_nastavak = dict(self.stanje.tipovi_igraca)
        else:
            tipovi_za_nastavak = dict(self.zapamceni_tipovi_igraca)

        try:
            ucitano_stanje = CuvanjeIgre.ucitaj_stanje_iz_fajla(
                putanja, tipovi_igraca=tipovi_za_nastavak
            )
        except Exception as greska:
            self.ui.prikazi_gresku("Neispravan fajl stanja", str(greska))
            return

        # Čuvamo uloge i za eventualno sledeće učitavanje
        self.zapamceni_tipovi_igraca = dict(ucitano_stanje.tipovi_igraca)

        if self.pocetni_prozor is not None:
            self.pocetni_prozor.zatvori()
            self.pocetni_prozor = None
        self.prozor.deiconify()

        self.stanje = ucitano_stanje
        self.poslednji_potez = None
        self.osvezi_prikaz()
        self.ui.prikazi_poruku_statusa("Stanje igre je uspešno učitano.", "green")