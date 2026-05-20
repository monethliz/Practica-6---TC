#Cerón Samperio Lizeth Montserrat
#Higuera Pineda Angel Abraham

import os
import shutil
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QTabWidget, QTextEdit, 
                             QFileDialog, QMessageBox, QSplitter, QGroupBox, QScrollArea)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import graphviz

class VistaAutomata:
    """Se encarga de darle formato de texto a las tuplas y de generar las imágenes de los grafos."""
    
    @staticmethod
    def formatear_quintupla(automata, nombre_automata):
        estados_str = "{" + ", ".join(sorted(list(automata.estados))) + "}"
        alfabeto_str = "{" + ", ".join(sorted(list(automata.alfabeto))) + "}"
        finales_str = "{" + ", ".join(sorted(list(automata.finales))) + "}"
        
        txt = f"--- Quíntupla del {nombre_automata} ---\n"
        txt += f"Q = {estados_str}\n"
        txt += f"Σ = {alfabeto_str}\n"
        txt += f"q0 = {automata.inicial}\n"
        txt += f"F = {finales_str}\n"
        return txt

    @staticmethod
    def formatear_tabla(automata):
        alfabeto = sorted(list(automata.alfabeto))
        lineas = []
        encabezado = f"{'Edo':<8} | " + " | ".join(f"{simb:<8}" for simb in alfabeto)
        lineas.append(encabezado)
        lineas.append("-" * len(encabezado))

        for estado in sorted(list(automata.estados)):
            fila = [f"{estado:<8}"]
            for simb in alfabeto:
                destinos = automata.obtener_destinos(estado, simb)
                if destinos and '-' not in destinos:
                    texto_destinos = ",".join(sorted(list(destinos)))
                else:
                    texto_destinos = "-"
                fila.append(f"{texto_destinos:<8}")
            lineas.append(" | ".join(fila))
            
        return "\n".join(lineas) + "\n"

    @staticmethod
    def generar_imagen_grafo(automata, ruta_salida_sin_extension):
        """Genera un archivo PNG del autómata usando Graphviz."""
        dot = graphviz.Digraph(format='png')
        dot.attr(rankdir='LR', size='8,5') # LR = Left to Right
        
        # Configurar nodos
        for estado in sorted(list(automata.estados)):
            if estado in automata.finales:
                dot.node(estado, shape='doublecircle', style='filled', fillcolor='#E3F2FD')
            else:
                dot.node(estado, shape='circle', style='filled', fillcolor='#FFFFFF')
        
        # Nodo inicial invisible para la flecha de entrada
        dot.node('start', shape='point', width='0')
        dot.edge('start', automata.inicial)

        # Configurar transiciones
        for origen, transiciones in automata.transiciones.items():
            for simbolo, destinos in transiciones.items():
                for destino in destinos:
                    if destino != '-':
                        # Formatear el símbolo vacío para que se vea bien
                        etiqueta = 'ε' if simbolo in ['ε', 'λ', 'e', 'E'] else simbolo
                        dot.edge(origen, destino, label=etiqueta)

        # Renderizar y limpiar el archivo intermedio
        # Esto guardará un archivo llamado "ruta_salida.png"
        dot.render(ruta_salida_sin_extension, cleanup=True)


class InterfazConversor(QMainWindow):
    def __init__(self, controlador):
        super().__init__()
        self.controlador = controlador
        self.setWindowTitle("Práctica 5 - Conversor de AFN a AFD")
        self.resize(1000, 750)
        
        self.reporte_generado = ""
        self.ruta_tmp_afn = "tmp_afn" # Se guardará como tmp_afn.png
        self.ruta_tmp_afd = "tmp_afd" # Se guardará como tmp_afd.png

        self.aplicar_tema()
        self.crear_interfaz()

    def aplicar_tema(self):
        estilo = """
            QMainWindow { background-color: #FFFFFF; }
            QWidget { background-color: #FFFFFF; color: #333333; font-family: Arial, sans-serif; }
            QPushButton {
                background-color: #1976D2; color: #FFFFFF; font-weight: bold;
                border: 1px solid #0D47A1; border-radius: 5px; padding: 8px 15px;
            }
            QPushButton:hover { background-color: #42A5F5; }
            QPushButton:disabled { background-color: #BBDEFB; color: #757575; border: 1px solid #EEEEEE; }
            QTextEdit {
                background-color: #FAFAFA; border: 2px solid #1976D2; border-radius: 4px;
                font-family: 'Courier New', monospace; font-size: 13px; padding: 5px;
            }
            QTabWidget::pane { border: 2px solid #1976D2; border-radius: 4px; }
            QTabBar::tab {
                background: #E3F2FD; border: 1px solid #1976D2; padding: 8px 20px;
                margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px;
            }
            QTabBar::tab:selected { background: #1976D2; color: #FFFFFF; font-weight: bold; }
            QGroupBox { border: 2px solid #42A5F5; border-radius: 5px; margin-top: 10px; font-weight: bold; }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 5px; }
            QScrollArea { border: none; background-color: #FAFAFA; }
            QLabel#lblEstado { font-style: italic; color: #757575; }
            QLabel#lblImagen { background-color: #FAFAFA; }
        """
        self.setStyleSheet(estilo)

    def crear_interfaz(self):
        widget_central = QWidget()
        layout_principal = QVBoxLayout()
        
        # --- MARCO SUPERIOR ---
        layout_top = QHBoxLayout()
        self.btn_cargar = QPushButton("Cargar Archivo (.txt)")
        self.btn_cargar.clicked.connect(self.cargar_y_convertir)
        layout_top.addWidget(self.btn_cargar)
        
        self.lbl_estado = QLabel("Esperando archivo...")
        self.lbl_estado.setObjectName("lblEstado")
        layout_top.addWidget(self.lbl_estado)
        layout_top.addStretch()
        layout_principal.addLayout(layout_top)
        
        # --- PESTAÑAS ---
        self.tabs = QTabWidget()
        
        # Pestaña 1: Texto
        tab_texto = QWidget()
        layout_texto = QVBoxLayout()
        layout_btn_txt = QHBoxLayout()
        self.btn_guardar_txt = QPushButton("Guardar Reporte (.txt)")
        self.btn_guardar_txt.setEnabled(False)
        self.btn_guardar_txt.clicked.connect(self.guardar_reporte)
        layout_btn_txt.addWidget(self.btn_guardar_txt)
        layout_btn_txt.addStretch()
        
        self.area_texto = QTextEdit()
        self.area_texto.setReadOnly(True)
        
        layout_texto.addLayout(layout_btn_txt)
        layout_texto.addWidget(self.area_texto)
        tab_texto.setLayout(layout_texto)
        
        # Pestaña 2: VISUALIZADOR DE GRAFOS
        tab_grafos = QWidget()
        layout_grafos = QVBoxLayout()
        
        layout_btn_grafos = QHBoxLayout()
        self.btn_guardar_imgs = QPushButton("Exportar Imágenes (.png)")
        self.btn_guardar_imgs.setEnabled(False)
        self.btn_guardar_imgs.clicked.connect(self.guardar_imagenes)
        layout_btn_grafos.addWidget(self.btn_guardar_imgs)
        layout_btn_grafos.addStretch()
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Grupo AFN (Izquierda)
        grupo_afn = QGroupBox("Grafo: AFN de Entrada")
        layout_grupo_afn = QVBoxLayout()
        scroll_afn = QScrollArea()
        scroll_afn.setWidgetResizable(True)
        self.lbl_img_afn = QLabel("La imagen aparecerá aquí")
        self.lbl_img_afn.setObjectName("lblImagen")
        self.lbl_img_afn.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll_afn.setWidget(self.lbl_img_afn)
        layout_grupo_afn.addWidget(scroll_afn)
        grupo_afn.setLayout(layout_grupo_afn)
        
        # Grupo AFD (Derecha)
        grupo_afd = QGroupBox("Grafo: AFD Generado")
        layout_grupo_afd = QVBoxLayout()
        scroll_afd = QScrollArea()
        scroll_afd.setWidgetResizable(True)
        self.lbl_img_afd = QLabel("La imagen aparecerá aquí")
        self.lbl_img_afd.setObjectName("lblImagen")
        self.lbl_img_afd.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll_afd.setWidget(self.lbl_img_afd)
        layout_grupo_afd.addWidget(scroll_afd)
        grupo_afd.setLayout(layout_grupo_afd)
        
        splitter.addWidget(grupo_afn)
        splitter.addWidget(grupo_afd)
        
        layout_grafos.addLayout(layout_btn_grafos)
        layout_grafos.addWidget(splitter)
        tab_grafos.setLayout(layout_grafos)
        
        # Agregar pestañas
        self.tabs.addTab(tab_texto, "Conversión de Texto")
        self.tabs.addTab(tab_grafos, "Visualizador de Grafos")
        
        layout_principal.addWidget(self.tabs)
        widget_central.setLayout(layout_principal)
        self.setCentralWidget(widget_central)

    def cargar_y_convertir(self):
        ruta_archivo, _ = QFileDialog.getOpenFileName(self, "Seleccionar archivo AFN", "", "Archivos de texto (*.txt);;Todos los archivos (*)")
        if not ruta_archivo: return

        self.lbl_estado.setText("Procesando y generando grafos...")
        self.lbl_estado.setStyleSheet("color: #1976D2; font-weight: bold;")
        QApplication.processEvents()

        try:
            # 1. El controlador hace toda la lógica matemática y de lectura
            self.reporte_generado = self.controlador.procesar_archivos(ruta_archivo)
            
            # 2. Generamos los grafos temporales
            VistaAutomata.generar_imagen_grafo(self.controlador.afn, self.ruta_tmp_afn)
            VistaAutomata.generar_imagen_grafo(self.controlador.afd, self.ruta_tmp_afd)

            # 3. Actualizamos la Interfaz Gráfica
            self.area_texto.setPlainText(self.reporte_generado)
            
            self.lbl_img_afn.setPixmap(QPixmap(self.ruta_tmp_afn + ".png"))
            self.lbl_img_afd.setPixmap(QPixmap(self.ruta_tmp_afd + ".png"))
            
            self.btn_guardar_txt.setEnabled(True)
            self.btn_guardar_imgs.setEnabled(True)

            self.lbl_estado.setText("¡Conversión y graficado exitosos!")
            self.lbl_estado.setStyleSheet("color: #2E7D32; font-weight: bold;")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Ocurrió un error:\n\n{str(e)}")
            self.lbl_estado.setText("Error en la conversión.")
            self.lbl_estado.setStyleSheet("color: #D32F2F; font-weight: bold;")

    def guardar_reporte(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar reporte de texto", "Reporte_AFD.txt", "Archivos de texto (*.txt)")
        if ruta:
            try:
                # Delegamos el guardado al controlador
                self.controlador.guardar_reporte_texto(ruta, self.reporte_generado)
                QMessageBox.information(self, "Éxito", f"Reporte guardado en:\n{ruta}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar el archivo:\n{str(e)}")

    def guardar_imagenes(self):
        opciones = QFileDialog.Option.ShowDirsOnly | QFileDialog.Option.DontUseNativeDialog
        carpeta = QFileDialog.getExistingDirectory(self, "Selecciona la CARPETA para guardar los PNGs", "", options=opciones)
        
        if not carpeta: return

        try:
            # Delegamos la copia de archivos al controlador
            self.controlador.exportar_imagenes(carpeta, self.ruta_tmp_afn, self.ruta_tmp_afd)
            
            QMessageBox.information(
                self, "¡Imágenes Exportadas!", 
                f"Se guardaron correctamente en:\n{carpeta}\n\n1. AFN_entrada.png\n2. AFD_salida.png"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error al guardar", f"Revisa los permisos de la carpeta. Detalles:\n{str(e)}")