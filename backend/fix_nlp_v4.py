"""
Script para dar prioridad a detección de edad cuando hay producto seleccionado
"""
import re

print("Arreglando deteccion de edad en conversational_nlp.py...")

with open('conversational_nlp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Buscar la función analyze_conversation_intent y reemplazarla
# Necesitamos detectar edad ANTES de buscar productos cuando ya hay producto en contexto

old_pattern = r'def analyze_conversation_intent\(self, text: str, context: Dict\) -> Dict:.*?return result'

import re as regex_module

# Encontrar la función completa
match = regex_module.search(
    r'(    def analyze_conversation_intent\(self, text: str, context: Dict\) -> Dict:.*?)(\n    def |\Z)',
    content,
    regex_module.DOTALL
)

if match:
    old_function = match.group(1)

    new_function = '''    def analyze_conversation_intent(self, text: str, context: Dict) -> Dict:
        """
        Analizar la intención del usuario en el contexto de la conversación
        """
        normalized = self.normalize_text(text)
        result = {
            "text": text,
            "normalized": normalized,
            "intent": None,
            "entities": {},
            "confidence": 0.0
        }

        # Detectar saludo
        if self.detect_greeting(text):
            result["intent"] = "greeting"
            result["confidence"] = 0.95
            return result  # Salir temprano, es solo un saludo

        # PRIMERO: Verificar si hay patrón explícito de nombre (alta prioridad)
        has_name_pattern = bool(re.search(r"(?:me llamo|mi nombre|soy|pueden decirme)", text, re.IGNORECASE))

        if has_name_pattern and not context.get("user_name"):
            # Si hay patrón de nombre, SOLO extraer nombre, NO buscar productos
            name = self.extract_name(text)
            if name:
                result["entities"]["name"] = name
                result["intent"] = "provide_name"
                result["confidence"] = 0.95
                return result

        # SEGUNDO: Si YA HAY producto seleccionado, lo siguiente que esperamos es EDAD
        # Detectar edad ANTES de buscar más productos
        if context.get("selected_product"):
            age_info = self.extract_age_group(text)
            if age_info:
                result["entities"]["age"] = age_info
                result["intent"] = "provide_age"
                result["confidence"] = age_info["confidence"]
                return result

        # TERCERO: Si YA HAY una línea seleccionada, SOLO buscar productos en esa línea
        current_line = context.get("selected_line")

        if current_line:
            # Ya tenemos línea, SOLO buscar producto
            product = self.find_best_product(text, current_line)
            if product and product["confidence"] > 0.25:  # Threshold bajo para productos
                result["entities"]["product"] = product
                result["intent"] = "mention_product"
                result["confidence"] = product["confidence"]
                return result

        # CUARTO: Si NO hay línea, buscar línea de productos
        product_line = self.find_best_product_line(text)
        if product_line and product_line["confidence"] > 0.5:  # Threshold más alto para líneas
            result["entities"]["product_line"] = product_line
            result["intent"] = "mention_product_line"
            result["confidence"] = product_line["confidence"]
            return result

        # QUINTO: Buscar producto en TODAS las líneas (si no encontramos línea específica)
        product = self.find_best_product(text, None)
        if product and product["confidence"] > 0.4:
            result["entities"]["product"] = product
            result["intent"] = "mention_product"
            result["confidence"] = product["confidence"]
            return result

        # SEXTO: Extraer nombre (solo si NO tenemos nada más)
        if not context.get("user_name"):
            name = self.extract_name(text)
            if name:
                result["entities"]["name"] = name
                result["intent"] = "provide_name"
                result["confidence"] = 0.8
                return result

        # SEPTIMO: Detectar edad (si no se detectó antes)
        age_info = self.extract_age_group(text)
        if age_info:
            result["entities"]["age"] = age_info
            result["intent"] = "provide_age"
            result["confidence"] = age_info["confidence"]
            return result

        # Si no se detectó nada específico, es un comentario general
        result["intent"] = "general_comment"
        result["confidence"] = 0.5
        return result'''

    content = content.replace(old_function, new_function)

    with open('conversational_nlp.py', 'w', encoding='utf-8') as f:
        f.write(content)

    print("[OK] Archivo conversational_nlp.py actualizado!")
    print("")
    print("Cambios aplicados:")
    print("1. Si HAY producto en contexto -> Detecta edad PRIMERO")
    print("2. Solo si NO es edad -> Busca productos")
    print("")
    print("Flujo mejorado:")
    print("  - Saludo -> Sale")
    print("  - Patron nombre -> Extrae nombre -> Sale")
    print("  - SI producto en contexto -> Busca EDAD primero -> Sale")
    print("  - SI linea en contexto -> Busca producto -> Sale")
    print("  - Busca linea -> Sale")
    print("  - Busca producto -> Sale")
    print("  - Edad (fallback)")
    print("")
    print("Reinicia el servidor: python main_conversational.py")
else:
    print("[ERROR] No se pudo encontrar la funcion analyze_conversation_intent")
