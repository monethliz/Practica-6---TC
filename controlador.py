#Cerón Samperio Lizeth Montserrat
#Higuera Pineda Angel Abraham

from modelo import Automata, ConvertidorAFN
from vista import VistaAutomata
import os
import shutil

class ControladorAutomata:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.afn = Automata()
        self.afd = None
        self.mapeo = {}

    def cargar_archivo(self, ruta):
        self.reiniciar() 
        
        with open(ruta, 'r', encoding='utf-8') as f:
            lineas = [linea.strip() for linea in f if linea.strip()]

        estados_lista = lineas[0].split()
        self.afn.estados = set(estados_lista)
        self.afn.inicial = lineas[1]
        self.afn.finales = set(lineas[2].split())
        
        alfabeto_lista = lineas[3].split() 
        self.afn.alfabeto = set(alfabeto_lista + ['ε'])
        
        columnas_simbolos = alfabeto_lista + ['ε']
        idx_linea = 4
        
        for estado in estados_lista:
            if idx_linea >= len(lineas): break
            transiciones_fila = lineas[idx_linea].split()
            for i, dest_str in enumerate(transiciones_fila):
                if dest_str != '-':
                    destinos_individuales = dest_str.split(',')
                    simbolo_actual = columnas_simbolos[i]
                    self.afn.agregar_transicion(estado, simbolo_actual, set(destinos_individuales))
            idx_linea += 1

    def obtener_reporte_conversion(self):
        self.afd, self.mapeo = ConvertidorAFN.convertir_a_afd(self.afn)

        reporte = "REPORTE DE CONVERSIÓN: AFN A AFD\n"
        reporte += "="*50 + "\n\n"
        reporte += VistaAutomata.formatear_quintupla(self.afn, "AFN Original") + "\n"
        reporte += "Tabla de Transiciones AFN:\n"
        reporte += VistaAutomata.formatear_tabla(self.afn) + "\n"
        reporte += "="*50 + "\n\n"
        reporte += VistaAutomata.formatear_quintupla(self.afd, "AFD Equivalente") + "\n"
        reporte += "Tabla de Transiciones AFD:\n"
        reporte += VistaAutomata.formatear_tabla(self.afd) + "\n"
        
        reporte += "Correspondencia de Estados (Cerraduras):\n"
        for nombre_afd, conjunto_afn in sorted(self.mapeo.items()):
            conjunto_str = "{" + ", ".join(sorted(list(conjunto_afn))) + "}"
            reporte += f"{nombre_afd} = {conjunto_str}\n"

        return reporte

    def procesar_archivos(self, ruta_archivo):
        """Carga el archivo, convierte el autómata y genera el reporte."""
        self.cargar_archivo(ruta_archivo)
        return self.obtener_reporte_conversion()

    def guardar_reporte_texto(self, ruta_destino, contenido):
        """Lógica pura para guardar un archivo de texto."""
        with open(ruta_destino, 'w', encoding='utf-8') as f:
            f.write(contenido)

    def exportar_imagenes(self, carpeta_destino, ruta_tmp_afn, ruta_tmp_afd):
        """Lógica pura para copiar y renombrar las imágenes a su destino final."""
        destino_afn = os.path.join(carpeta_destino, "AFN_entrada.png")
        destino_afd = os.path.join(carpeta_destino, "AFD_salida.png")
        
        shutil.copy(ruta_tmp_afn + ".png", destino_afn)
        shutil.copy(ruta_tmp_afd + ".png", destino_afd)
        
        return destino_afn, destino_afd