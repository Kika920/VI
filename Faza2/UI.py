# UI.py
# Tkinter korisnički interfejs za prikaz table, rezultata, statusa i palete boja.

from tkinter import *
from tkinter import messagebox
import Konstante


class UI:

    def __init__(self, prozor, kontroler):
        self.prozor = prozor
        self.kontroler = kontroler

        self.prozor.configure(bg="white")
        self.prozor.geometry(
            f"{Konstante.DIMENZIJA_PROZORA_SIRINA}x{Konstante.DIMENZIJA_PROZORA_VISINA}"
        )
        self.prozor.title("Territory Duel - Faza II")
        self.prozor.resizable(False, False)

        # Gornji panel za dugmad i prikaz rezultata/statusa
        self.kontrolni_panel = Frame(self.prozor, bg="#F0F0F0", width=720, height=110)
        self.kontrolni_panel.place(x=0, y=0)
        self._kreiraj_kontrole_podesavanja()

        # Srednji panel za iscrtavanje table N x N
        self.gornji_panel = Frame(self.prozor, bg="#EAEAEA", width=720, height=550)
        self.gornji_panel.place(x=0, y=110)

        # Donji panel za paletu od K boja
        self.donji_panel = Frame(self.prozor, bg="white", width=720, height=100)
        self.donji_panel.place(x=0, y=660)

    def _kreiraj_kontrole_podesavanja(self):
        # Dugme za otvaranje početnog prozora i pokretanje nove igre
        Button(
            self.kontrolni_panel, text="Nova igra", bg="#4A78B8", fg="white",
            font=("Arial", 10, "bold"),
            command=self.kontroler.otvori_pocetni_prozor,
        ).place(x=15, y=12, width=130, height=32)

        # Dugme za ručno prebacivanje poteza na drugog igrača
        Button(
            self.kontrolni_panel, text="Sledeći na potezu", bg="#E0E0E0", fg="#222222",
            font=("Arial", 9, "bold"),
            command=self.kontroler.prebaci_na_sledeceg_igraca,
        ).place(x=155, y=12, width=150, height=32)

        # Dugme za čuvanje trenutnog stanja u JSON datoteku
        Button(
            self.kontrolni_panel, text="Sačuvaj", bg="#4CAF50", fg="white",
            font=("Arial", 9, "bold"),
            command=self.kontroler.sacuvaj_igru,
        ).place(x=315, y=12, width=95, height=32)

        # Dugme za učitavanje je dostupno u početnom prozoru; po želji se može odkomentarisati i ovde
        # Button(
        #     self.kontrolni_panel, text="Učitaj", bg="#FF9800", fg="white",
        #     font=("Arial", 9, "bold"),
        #     command=self.kontroler.ucitaj_igru,
        # ).place(x=420, y=12, width=95, height=32)

        self.rezultat_labela = Label(
            self.kontrolni_panel, text="Region P1: 0 | Region P2: 0",
            bg="#F0F0F0", fg="#111111", font=("Arial", 10, "bold"),
        )
        self.rezultat_labela.place(x=15, y=55)

        self.status_labela = Label(
            self.kontrolni_panel, text="", bg="#F0F0F0", fg="#333333",
            font=("Arial", 9, "italic"),
        )
        self.status_labela.place(x=15, y=80)

    def prikazi_gresku(self, naslov, poruka):
        # Prikazuje prozor sa porukom o grešci
        messagebox.showerror(naslov, poruka)

    def iscrtaj_tablu(self, stanje, dozvoljeni_potezi, broj_p1, broj_p2, kraj, razlog, poslednji_potez):
        # Iscrtava celu tablu N x N, paletu boja i statusne informacije
        if not hasattr(self, "platno"):
            self.platno = Canvas(self.gornji_panel, width=720, height=550,
                                 bg="#EAEAEA", highlightthickness=0)
            self.platno.place(x=0, y=0)
        self.platno.delete("all")

        n = stanje.n
        velicina_table_px = 510
        velicina_polja = velicina_table_px / n
        pocetni_x = (720 - velicina_table_px) / 2
        pocetni_y = (550 - velicina_table_px) / 2

        for r in range(n):
            for c in range(n):
                polje = stanje.tabla[r][c]
                x = pocetni_x + c * velicina_polja
                y = pocetni_y + r * velicina_polja
                je_p1 = r == 0 and c == 0
                je_p2 = r == n - 1 and c == n - 1
                self._iscrtaj_polje(polje, velicina_polja, x, y, je_p1, je_p2)

        self._prikazi_paletu_boja(stanje, dozvoljeni_potezi, kraj)
        self._osvezi_rezultat_i_status(stanje, dozvoljeni_potezi, broj_p1, broj_p2, kraj, razlog, poslednji_potez)

    def _iscrtaj_tackicu(self, cx, cy, r, vlasnik, tekst=None, velicina_polja=0):
        # Iscrtava oznaku pripadnosti polja za P1 (crna) ili P2 (bela)
        if vlasnik == Konstante.P1:
            popuna, okvir = "black", "white"
        else:
            popuna, okvir = "white", "black"
        self.platno.create_oval(cx - r, cy - r, cx + r, cy + r,
                                fill=popuna, outline=okvir, width=2 if tekst else 1.8)
        if tekst and velicina_polja >= 16:
            self.platno.create_text(cx, cy, text=tekst, fill=okvir,
                                    font=("Arial", max(6, int(velicina_polja * 0.24)), "bold"))

    def _iscrtaj_polje(self, polje, velicina_polja, x_poz, y_poz, je_pocetno_p1=False, je_pocetno_p2=False):
        # Iscrtava jedno polje table i oznaku vlasnika ako polje nije neutralno
        boja_hex = (
            Konstante.SVE_BOJE[polje.boja_indeks]
            if 0 <= polje.boja_indeks < len(Konstante.SVE_BOJE)
            else "#FFFFFF"
        )
        self.platno.create_rectangle(
            x_poz, y_poz, x_poz + velicina_polja, y_poz + velicina_polja,
            fill=boja_hex, outline="#E0E0E0",
        )
        cx = x_poz + velicina_polja / 2
        cy = y_poz + velicina_polja / 2

        if polje.vlasnik == Konstante.NEUTRALNO:
            return
        if je_pocetno_p1 and polje.vlasnik == Konstante.P1:
            self._iscrtaj_tackicu(cx, cy, max(4, velicina_polja * 0.34), Konstante.P1, "P1", velicina_polja)
        elif je_pocetno_p2 and polje.vlasnik == Konstante.P2:
            self._iscrtaj_tackicu(cx, cy, max(4, velicina_polja * 0.34), Konstante.P2, "P2", velicina_polja)
        else:
            self._iscrtaj_tackicu(cx, cy, max(3.5, velicina_polja * 0.17), polje.vlasnik)

    def _prikazi_paletu_boja(self, stanje, dozvoljeni_potezi, kraj):
        # Iscrtava K dugmadi za izbor boje; nedozvoljene boje označava sa ✕
        for widget in self.donji_panel.winfo_children():
            widget.destroy()

        k = stanje.k
        lista_boja_k = Konstante.SVE_BOJE[:k]
        razmak = 8
        ukupna_sirina = 680
        sirina_dugmeta = min(65, (ukupna_sirina - (k - 1) * razmak) / k)
        visina_dugmeta = 38
        stvarna_ukupna_sirina = k * sirina_dugmeta + (k - 1) * razmak
        pocetni_x = (720 - stvarna_ukupna_sirina) / 2

        tipovi = getattr(stanje, "tipovi_igraca", None) or {}
        trenutni_tip = tipovi.get(stanje.na_potezu, "Čovek")
        stanje_dugmeta = "normal" if (trenutni_tip == "Čovek" and not kraj) else "disabled"

        for indeks_boje in range(k):
            boja_hex = lista_boja_k[indeks_boje]
            je_dozvoljen = indeks_boje in dozvoljeni_potezi
            tekst_dugmeta = "" if je_dozvoljen else "✕"

            dugme = Button(
                self.donji_panel,
                text=tekst_dugmeta,
                bg=boja_hex,
                activebackground=boja_hex,
                fg="#333333",
                font=("Arial", 14, "bold"),
                relief="flat",
                state=stanje_dugmeta,
                command=lambda b=indeks_boje: self.kontroler.obradi_klik_na_boju(b),
            )
            dugme.place(
                x=pocetni_x + indeks_boje * (sirina_dugmeta + razmak),
                y=20,
                width=sirina_dugmeta,
                height=visina_dugmeta,
            )

    def _osvezi_rezultat_i_status(self, stanje, dozvoljeni_potezi, broj_p1, broj_p2, kraj, razlog, poslednji_potez):
        # Ažurira prikaz veličine regiona oba igrača i poruku ko je na potezu
        self.rezultat_labela.config(
            text=f"Region P1: {broj_p1} | Region P2: {broj_p2}"
        )

        na_potezu_tekst = "P1" if stanje.na_potezu == Konstante.P1 else "P2"
        trenutni_tip = stanje.tipovi_igraca.get(stanje.na_potezu, "Čovek")

        if kraj:
            self.status_labela.config(text=f"KRAJ IGRE! {razlog}", fg="red")
        else:
            potez_info = (
                f" | Poslednji potez: #{poslednji_potez}"
                if poslednji_potez is not None
                else ""
            )
            self.status_labela.config(
                text=(
                    f"Na potezu: {na_potezu_tekst} ({trenutni_tip}) | "
                    f"Dozvoljene boje: {len(dozvoljeni_potezi)}{potez_info}"
                ),
                fg="#222222",
            )

    def prikazi_poruku_statusa(self, tekst, boja="#222222"):
        # Ispisuje statusnu poruku u gornjem panelu
        self.status_labela.config(text=tekst, fg=boja)