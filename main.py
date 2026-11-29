"""Punto de entrada: python3 main.py."""
import tkinter as tk
from juego.interfaz import Interfaz


def main():
    ventana = tk.Tk()
    Interfaz(ventana)
    ventana.mainloop()


if __name__ == '__main__':
    main()
