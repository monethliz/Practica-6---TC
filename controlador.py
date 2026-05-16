# controlador.py
from modelo import Automata, ConvertidorAFN
from vista import VistaAutomata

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

    def obtener_archivos_jflap(self):
        """Retorna el código XML en texto plano para el AFN y el AFD"""
        xml_afn = VistaAutomata.generar_xml_jflap(self.afn)
        xml_afd = VistaAutomata.generar_xml_jflap(self.afd)
        return xml_afn, xml_afd