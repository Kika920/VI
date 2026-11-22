# Polje.py
import Konstante


class Polje:
    #cuva podatke o jednom polju u tabli idk da li treba da se radi kao oop ali ja sam razdvojila polje i tablu

    def __init__(self, red, kolona, boja_indeks, vlasnik=Konstante.NEUTRALNO):
        self.red = red
        self.kolona = kolona
        self.boja_indeks = boja_indeks
        self.vlasnik = vlasnik