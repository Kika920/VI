import Konstante

class Polje:
    def __init__(self, red, kolona, boja_indeks, vlasnik=Konstante.NEUTRALNO):
        self.red = red
        self.kolona = kolona
        self.boja_indeks = boja_indeks
        self.vlasnik = vlasnik