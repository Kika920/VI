import Konstante

class StanjeIgre:
  #Struktura podataka koja predstavlja kompletno stanje igre

    def __init__(self, n, k, tabla_polja, na_potezu, tipovi_igraca=None, istorija_poteza=None):
        self.n = n  # Dimenzija table N x N
        self.k = k  # Broj različitih boja
        self.tabla = tabla_polja  # Matrica objekata klase Polje [n][n]
        self.na_potezu = na_potezu  # Konstante.P1 ili Konstante.P2
        self.tipovi_igraca = tipovi_igraca or {
            #mogu da igraju i dva coveka ako ne prosledim tip igraca 
            Konstante.P1: "Čovek",
            Konstante.P2: "Čovek",
        }
        # Pripremljeno za buduću istoriju poteza 
        self.istorija_poteza = list(istorija_poteza) if istorija_poteza is not None else []
