from tkinter import *
from tkinter import messagebox
import Konstante


class PocetniProzor:

    def __init__(self, roditelj, kontroler, podrazumevano=None):
        self.kontroler = kontroler
        p = {"n": "10", "k": "8", "tip_p1": "Čovek", "tip_p2": "Računar", "prvi": Konstante.P1}
        if podrazumevano:
            p.update(podrazumevano)

        self.prozor = Toplevel(roditelj)
        self.prozor.title("Territory Duel - Podešavanje igre")
        self.prozor.configure(bg="#F0F0F0")
        self.prozor.resizable(False, False)
        self.prozor.protocol("WM_DELETE_WINDOW", self.kontroler.zatvori_pocetni_prozor)

        sirina, visina = 380, 330
        x = (self.prozor.winfo_screenwidth() - sirina) // 2
        y = (self.prozor.winfo_screenheight() - visina) // 2
        self.prozor.geometry(f"{sirina}x{visina}+{x}+{y}")

        # Naslov igre
        Label(self.prozor, text="Borba za teritoriju", bg="#F0F0F0",
              fg="#1F497D", font=("Arial", 16, "bold")).place(x=0, y=15, width=sirina)

        # Unos dimenzije table N
        Label(self.prozor, text=f"Dimenzija table N ({Konstante.MIN_N}-{Konstante.MAX_N}):",
              bg="#F0F0F0", font=("Arial", 10, "bold")).place(x=20, y=65)
        self.unos_n = Entry(self.prozor, width=6)
        self.unos_n.insert(0, p["n"])
        self.unos_n.place(x=290, y=65)

        # Unos broja boja K
        Label(self.prozor, text=f"Broj boja K ({Konstante.MIN_K}-{Konstante.MAX_K}):",
              bg="#F0F0F0", font=("Arial", 10, "bold")).place(x=20, y=100)
        self.unos_k = Entry(self.prozor, width=6)
        self.unos_k.insert(0, p["k"])
        self.unos_k.place(x=290, y=100)

        # Izbor tipa igrača P1 (Čovek ili Računar) 
        Label(self.prozor, text="Igrač P1 (gore-levo):", bg="#F0F0F0",
              font=("Arial", 10, "bold")).place(x=20, y=140)
        self.tip_p1 = StringVar(value=p["tip_p1"])
        Radiobutton(self.prozor, text="Čovek", variable=self.tip_p1,
                    value="Čovek", bg="#F0F0F0").place(x=190, y=138)
        Radiobutton(self.prozor, text="Računar", variable=self.tip_p1,
                    value="Računar", bg="#F0F0F0").place(x=270, y=138)

        # Izbor tipa igrača P2 (Čovek ili Računar) 
        Label(self.prozor, text="Igrač P2 (dole-desno):", bg="#F0F0F0",
              font=("Arial", 10, "bold")).place(x=20, y=175)
        self.tip_p2 = StringVar(value=p["tip_p2"])
        Radiobutton(self.prozor, text="Čovek", variable=self.tip_p2,
                    value="Čovek", bg="#F0F0F0").place(x=190, y=173)
        Radiobutton(self.prozor, text="Računar", variable=self.tip_p2,
                    value="Računar", bg="#F0F0F0").place(x=270, y=173)

        # Izbor koji igrač kreće prvi
        Label(self.prozor, text="Koji igrač kreće prvi:", bg="#F0F0F0",
              font=("Arial", 10, "bold")).place(x=20, y=210)
        self.prvi_igrac = IntVar(value=p["prvi"])
        Radiobutton(self.prozor, text="P1 (gore-levo)", variable=self.prvi_igrac,
                    value=Konstante.P1, bg="#F0F0F0").place(x=40, y=233)
        Radiobutton(self.prozor, text="P2 (dole-desno)", variable=self.prvi_igrac,
                    value=Konstante.P2, bg="#F0F0F0").place(x=200, y=233)

        # Dugme za pokretanje nove igre sa unetim parametrima
        Button(self.prozor, text="Započni igru", bg="#4A78B8", fg="white",
               font=("Arial", 10, "bold"),
               command=self.kontroler.potvrdi_pocetne_parametre
               ).place(x=35, y=280, width=145, height=38)

        # Dugme za učitavanje sačuvane igre direktno sa početnog ekrana
        Button(self.prozor, text="Učitaj igru", bg="#FF9800", fg="white",
               font=("Arial", 10, "bold"),
               command=self.kontroler.ucitaj_igru
               ).place(x=195, y=280, width=145, height=38)

        self.prozor.bind("<Return>", lambda e: self.kontroler.potvrdi_pocetne_parametre())
        self.prozor.focus_force()
        try:
            self.prozor.wait_visibility()
            self.prozor.grab_set()
        except TclError:
            pass

    def procitaj_vrednosti_unosa(self):
        return self.unos_n.get().strip(), self.unos_k.get().strip()

    def vrati_izabrane_tipove_igraca(self):
        return self.tip_p1.get(), self.tip_p2.get()

    def vrati_izabranog_prvog_igraca(self):
        return self.prvi_igrac.get()

    def prikazi_gresku(self, naslov, poruka):
        messagebox.showerror(naslov, poruka, parent=self.prozor)

    def podigni(self):
        self.prozor.lift()
        self.prozor.focus_force()

    def zatvori(self):
        try:
            self.prozor.grab_release()
        except TclError:
            pass
        self.prozor.destroy()