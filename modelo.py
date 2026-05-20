#Cerón Samperio Lizeth Montserrat
#Higuera Pineda Angel Abraham

class Automata:
    def __init__(self):
        self.estados = set()
        self.alfabeto = set()
        self.inicial = ""
        self.finales = set()
        self.transiciones = {}

    def agregar_transicion(self, origen, simbolo, destinos):
        if origen not in self.transiciones:
            self.transiciones[origen] = {}
        if simbolo not in self.transiciones[origen]:
            self.transiciones[origen][simbolo] = set()
        self.transiciones[origen][simbolo].update(destinos)

    def obtener_destinos(self, estado, simbolo):
        return self.transiciones.get(estado, {}).get(simbolo, set())

class ConvertidorAFN:
    @staticmethod
    def cerradura_epsilon(afn, estados):
        """
        Calcula C_e(x) = {x} U {v | v es alcanzable con transiciones epsilon a partir de x}
        """
        pila = list(estados)
        closure = set(estados)
        
        while pila:
            actual = pila.pop()
            # En la tabla, epsilon puede estar representado implícitamente, o como 'e', 'E', 'λ', 'ε'
            for simbolo_eps in ['ε', 'λ', 'e', 'E']:
                destinos = afn.obtener_destinos(actual, simbolo_eps)
                for destino in destinos:
                    if destino not in closure and destino != '-':
                        closure.add(destino)
                        pila.append(destino)
        return frozenset(closure)

    @staticmethod
    def mover(afn, estados, simbolo):
        """
        Mover(C, a) = { B | existe una transicion de e con a hacia el estado B }
        """
        destino_conjunto = set()
        for estado in estados:
            destinos = afn.obtener_destinos(estado, simbolo)
            for d in destinos:
                if d != '-':
                    destino_conjunto.add(d)
        return frozenset(destino_conjunto)

    @classmethod
    def ir_a(cls, afn, estados, simbolo):
        """
        Ir_A(C, a) = C_e(Mover(C, a))
        """
        conjunto_mover = cls.mover(afn, estados, simbolo)
        if not conjunto_mover:
            return frozenset()
        return cls.cerradura_epsilon(afn, conjunto_mover)

    @classmethod
    def generar_nombre_estado(cls, indice):
        """Genera nombres A, B, C... Z para los estados del AFD."""
        if indice < 26:
            return chr(65 + indice)
        return f"S{indice}"

    @classmethod
    def convertir_a_afd(cls, afn):
        """
        Algoritmo principal de conversion de AFN a AFD.
        """
        afd = Automata()
        # El alfabeto del AFD es el mismo que el del AFN sin los simbolos vacios
        afd.alfabeto = set(s for s in afn.alfabeto if s not in ['ε', 'λ', 'e', 'E'])
        
        estados_descubiertos = {} # {frozenset_estados: 'A'}
        mapeo_inverso = {}        # {'A': frozenset_estados}
        contador_nombres = 0

        # 1. Se calcula la C_e del estado inicial del AFN, será el S0 (A) del AFD
        s0_conjunto = cls.cerradura_epsilon(afn, {afn.inicial})
        nombre_s0 = cls.generar_nombre_estado(contador_nombres)
        
        estados_descubiertos[s0_conjunto] = nombre_s0
        mapeo_inverso[nombre_s0] = s0_conjunto
        
        afd.inicial = nombre_s0
        afd.estados.add(nombre_s0)
        contador_nombres += 1

        # 2. S0 será el primer estado a evaluar
        pila_evaluacion = [s0_conjunto]

        # 4. Repetir hasta que no surjan estados diferentes
        while pila_evaluacion:
            conjunto_actual = pila_evaluacion.pop(0)
            nombre_actual = estados_descubiertos[conjunto_actual]

            # Si contiene un estado final del AFN, el nuevo estado es final
            if any(est in afn.finales for est in conjunto_actual):
                afd.finales.add(nombre_actual)

            # 3. Se calcula Ir_A para cada simbolo del alfabeto
            for simbolo in sorted(list(afd.alfabeto)):
                conjunto_destino = cls.ir_a(afn, conjunto_actual, simbolo)
                
                if not conjunto_destino:
                    continue # Transicion vacia / estado de error implícito

                # Si el conjunto resultante no ha sido descubierto, se agrega
                if conjunto_destino not in estados_descubiertos:
                    nombre_nuevo = cls.generar_nombre_estado(contador_nombres)
                    estados_descubiertos[conjunto_destino] = nombre_nuevo
                    mapeo_inverso[nombre_nuevo] = conjunto_destino
                    
                    afd.estados.add(nombre_nuevo)
                    pila_evaluacion.append(conjunto_destino)
                    contador_nombres += 1

                # Se registra la funcion de transicion
                afd.agregar_transicion(nombre_actual, simbolo, {estados_descubiertos[conjunto_destino]})

        return afd, mapeo_inverso