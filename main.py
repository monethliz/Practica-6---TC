# main.py
import tkinter as tk
from controlador import ControladorAutomata
from vista import InterfazConversor

def ejecutar():
    # 1. Crear ventana principal
    raiz = tk.Tk()
    
    # 2. Instanciar el controlador
    controlador = ControladorAutomata()
    
    # 3. Iniciar la vista (interfaz) pasándole la ventana y el controlador
    app = InterfazConversor(raiz, controlador)
    
    # 4. Arrancar la aplicación
    raiz.mainloop()

if __name__ == "__main__":
    ejecutar()