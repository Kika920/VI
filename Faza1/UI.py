from tkinter import *
from tkinter import messagebox
#vraca gresku ako ekspicitno ne ukljucim messagebox
import Konstante


class TerritoryDuelUI:
    #Kompletan Tkinter interfejs — iscrtava tablu, dugmad, paletu boja i prikaz rezultata

    def __init__(self, prozor, kontroler):
        self.prozor = prozor
        self.kontroler = kontroler

        self.prozor.configure(bg="white")
        self.prozor.geometry(
            f"{Konstante.DIMENZIJA_PROZORA_SIRINA}x{Konstante.DIMENZIJA_PROZORA_VISINA}"
        )
        self.prozor.title("Territory Duel - Faza I")
        self.prozor.resizable(False, False)

        #skroz na vrhu
        self.kontrolni_panel = Frame(self.prozor, bg="#F0F0F0", width=720, height=110)
        self.kontrolni_panel.place(x=0, y=0)
        self._kreiraj_kontrole_podesavanja()

        # Ispunjavamo celu širinu i dobijamo pravougaonik, ali se crta tabla N x N
        self.gornji_panel = Frame(self.prozor, bg="#EAEAEA", width=720, height=550)
        self.gornji_panel.place(x=0, y=110)

        self.donji_panel = Frame(self.prozor, bg="white", width=720, height=100)
        self.donji_panel.place(x=0, y=660)

    def _kreiraj_kontrole_podesavanja(self):
        Label(
            self.kontrolni_panel,
            text="Dimenzija N (2-30):",
            bg="#F0F0F0",
            font=("Arial", 9, "bold"),
        ).place(x=15, y=12)
        self.unos_n = Entry(self.kontrolni_panel, width=5)
        # podrazumevano stavljamo na 10 kao što su oni na prezentaciji pa to posle može da se menja
        self.unos_n.insert(0, "10")
        self.unos_n.place(x=140, y=12)

        Label(
            self.kontrolni_panel,
            text="Broj boja K (2-15):",
            bg="#F0F0F0",
            font=("Arial", 9, "bold"),
        ).place(x=15, y=42)
        self.unos_k = Entry(self.kontrolni_panel, width=5)
        self.unos_k.insert(0, "8")
        self.unos_k.place(x=140, y=42)

        Label(
            self.kontrolni_panel,
            text="Prvi igra (tip):",
            bg="#F0F0F0",
            font=("Arial", 9, "bold"),
        ).place(x=210, y=12)
        self.tip_prvog_igraca = StringVar(value="Čovek")
        Radiobutton(
            self.kontrolni_panel,
            text="Čovek",
            variable=self.tip_prvog_igraca,
            value="Čovek",
            bg="#F0F0F0",
        ).place(x=305, y=10)
        Radiobutton(
            self.kontrolni_panel,
            text="Računar",
            variable=self.tip_prvog_igraca,
            value="Računar",
            bg="#F0F0F0",
        ).place(x=375, y=10)

        Label(
            self.kontrolni_panel,
            text="Prvi na potezu:",
            bg="#F0F0F0",
            font=("Arial", 9, "bold"),
        ).place(x=210, y=42)
        self.oznaka_prvog_igraca = IntVar(value=Konstante.P1)
        Radiobutton(
            self.kontrolni_panel,
            text="P1 (gore-levo)",
            variable=self.oznaka_prvog_igraca,
            value=Konstante.P1,
            bg="#F0F0F0",
        ).place(x=305, y=40)
        Radiobutton(
            self.kontrolni_panel,
            text="P2 (dole-desno)",
            variable=self.oznaka_prvog_igraca,
            value=Konstante.P2,
            bg="#F0F0F0",
        ).place(x=415, y=40)

        Button(
            self.kontrolni_panel,
            text="Nova igra",
            bg="#4A78B8",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.kontroler.pokreni_novu_igru,
        ).place(x=560, y=16, width=130, height=32)

        Button(
            self.kontrolni_panel,
            text="Sledeći na potezu",
            bg="#E0E0E0",
            fg="#222222",
            font=("Arial", 8, "bold"),
            command=self.kontroler.prebaci_na_sledeceg_igraca,
        ).place(x=560, y=52, width=130, height=22)

        self.status_labela = Label(
            self.kontrolni_panel,
            text="",
            bg="#F0F0F0",
            fg="#333333",
            font=("Arial", 9, "italic"),
        )
        self.status_labela.place(x=15, y=78)

        self.rezultat_labela = Label(
            self.kontrolni_panel,
            text="Region P1: 0 | Region P2: 0",
            bg="#F0F0F0",
            fg="#111111",
            font=("Arial", 9, "bold"),
        )
        self.rezultat_labela.place(x=440, y=78)

    def procitaj_vrednosti_unosa(self):
        """Vraća sirove tekstualne vrednosti iz polja za unos N i K."""
        return self.unos_n.get().strip(), self.unos_k.get().strip()

    def vrati_izabrani_tip_prvog_igraca(self):
        return self.tip_prvog_igraca.get()

    def vrati_izabranog_prvog_igraca(self):
        return self.oznaka_prvog_igraca.get()

    def prikazi_gresku(self, naslov, poruka):
        messagebox.showerror(naslov, poruka)

    def iscrtaj_tablu(self, stanje, dozvoljeni_potezi, broj_p1, broj_p2, kraj, razlog, poslednji_potez):
        """Iscrtava celu N x N tablu na gornjem panelu."""
        for widget in self.gornji_panel.winfo_children():
            widget.destroy()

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
                je_p1 = r == 0 and c == 0 and polje.vlasnik == Konstante.P1
                je_p2 = r == n - 1 and c == n - 1 and polje.vlasnik == Konstante.P2
                self._iscrtaj_polje(polje, velicina_polja, x, y, je_p1, je_p2)

        self._prikazi_paletu_boja(stanje, dozvoljeni_potezi, kraj)
        self._osvezi_rezultat_i_status(stanje, dozvoljeni_potezi, broj_p1, broj_p2, kraj, razlog, poslednji_potez)

    def _iscrtaj_polje(self, polje, velicina_polja, x_poz, y_poz, je_pocetno_p1=False, je_pocetno_p2=False):
        #Kreira i iscrtava jedno kockasto polje na Canvas-u koji smo dobili iz tkintera
        boja_hex = (
            Konstante.SVE_BOJE[polje.boja_indeks]
            if 0 <= polje.boja_indeks < len(Konstante.SVE_BOJE)
            else "#FFFFFF"
        )

        platno = Canvas(
            self.gornji_panel,
            width=velicina_polja,
            height=velicina_polja,
            bg=boja_hex,
            highlightthickness=1,
            highlightbackground="#E0E0E0",
        )
        platno.place(x=x_poz, y=y_poz)

        centar = velicina_polja / 2

        # Početno polje P1 se oznacava kao pocetno samo ako još uvek pripada igracu P1 
        if je_pocetno_p1 and polje.vlasnik == Konstante.P1:
            r = max(4, velicina_polja * 0.34)
            platno.create_oval(
                centar - r, centar - r, centar + r, centar + r,
                fill="black", outline="white", width=2,
            )
            if velicina_polja >= 16:
                font_velicina = max(6, int(velicina_polja * 0.24))
                platno.create_text(
                    centar, centar,
                    text="P1", fill="white", font=("Arial", font_velicina, "bold"),
                )

        # Početno polje P2 se označava kao početno samo ako još uvek pripada igraču P2
        elif je_pocetno_p2 and polje.vlasnik == Konstante.P2:
            r = max(4, velicina_polja * 0.34)
            platno.create_oval(
                centar - r, centar - r, centar + r, centar + r,
                fill="white", outline="black", width=2,
            )
            if velicina_polja >= 16:
                font_velicina = max(6, int(velicina_polja * 0.24))
                platno.create_text(
                    centar, centar,
                    text="P2", fill="black", font=("Arial", font_velicina, "bold"),
                )

        # Ostala osvojena polja u regionu P1: crna tačkica sa belim okvirom
        elif polje.vlasnik == Konstante.P1:
            r = max(3.5, velicina_polja * 0.17)
            platno.create_oval(
                centar - r, centar - r, centar + r, centar + r,
                fill="black", outline="white", width=1.8,
            )

        # Ostala osvojena polja u regionu P2: bela tackica sa crnim okvirom 
        elif polje.vlasnik == Konstante.P2:
            r = max(3.5, velicina_polja * 0.17)
            platno.create_oval(
                centar - r, centar - r, centar + r, centar + r,
                fill="white", outline="black", width=1.8,
            )
#za kreiranje tackica moze i da se napravi posebna funkcija, a i ne mora
    def _prikazi_paletu_boja(self, stanje, dozvoljeni_potezi, kraj):
        #Iscrtava dugmad za izbor jedne od K boja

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
        """Ažurira labele rezultata i trenutnog statusa igre."""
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
        #Prikazuje proizvoljnu statusnu poruku (npr. neispravan ili odigran potez)
        self.status_labela.config(text=tekst, fg=boja)