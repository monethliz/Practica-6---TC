# main.py
import sys
from PyQt6.QtWidgets import QApplication
from controlador import ControladorAutomata
from vista import InterfazConversor

def main():
    # Instanciar la aplicación de Qt
    app = QApplication(sys.argv)
    
    # Inicializar el Controlador (tu lógica de negocio intacta)
    controlador = ControladorAutomata()
    
    # Inicializar la Vista de PyQt6 pasándole el controlador
    ventana = InterfazConversor(controlador)
    ventana.show()
    
    # Ejecutar el bucle de la aplicación
    sys.exit(app.exec())

if __name__ == "__main__":
    main()