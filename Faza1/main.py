# main.py
from tkinter import Tk
from KontrolerIgre import KontrolerIgre


def main():
    glavni_prozor = Tk()
    KontrolerIgre(glavni_prozor)
    glavni_prozor.mainloop()


if __name__ == "__main__":
    main()