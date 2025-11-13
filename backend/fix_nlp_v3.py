"""
Script para arreglar detección de productos cuando ya hay línea seleccionada
"""
import re

print("Arreglando lógica de contexto en conversational_nlp.py...")

with open('conversational_nlp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Mejorar analyze_conversation_intent para usar el contexto correctamente
old_analyze = '''    def analyze_conversation_intent(self, text: str, context: Dict) -> Dict:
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

        if has_name_pattern:
            # Si hay patrón de nombre, SOLO extraer nombre, NO buscar productos
            name = self.extract_name(text)
            if name:
                result["entities"]["name"] = name
                result["intent"] = "provide_name"
                result["confidence"] = 0.95
                return result

        # SEGUNDO: Detectar línea de productos (solo si NO hay patrón de nombre)
        product_line = self.find_best_product_line(text)
        if product_line and product_line["confidence"] > 0.4:  # Threshold más alto para evitar falsas detecciones
            result["entities"]["product_line"] = product_line
            if not result["intent"]:
                result["intent"] = "mention_product_line"
                result["confidence"] = product_line["confidence"]

        # TERCERO: Detectar producto específico
        current_line = context.get("selected_line")
        product = self.find_best_product(text, current_line)
        if product and product["confidence"] > 0.35:  # Threshold más alto
            result["entities"]["product"] = product
            if not result["intent"]:
                result["intent"] = "mention_product"
                result["confidence"] = product["confidence"]

        # CUARTO: Extraer nombre (solo si NO tenemos nada más)
        if not result["intent"] and not context.get("user_name"):
            name = self.extract_name(text)
            if name:
                result["entities"]["name"] = name
                result["intent"] = "provide_name"
                result["confidence"] = 0.8

        # QUINTO: Detectar edad
        age_info = self.extract_age_group(text)
        if age_info:
            result["entities"]["age"] = age_info
            if not result["intent"]:
                result["intent"] = "provide_age"
                result["confidence"] = age_info["confidence"]

        # Si no se detectó nada específico, es un comentario general
        if not result["intent"]:
            result["intent"] = "general_comment"
            result["confidence"] = 0.5

        return result'''

new_analyze = '''    def analyze_conversation_intent(self, text: str, context: Dict) -> Dict:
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

        # SEGUNDO: Si YA HAY una línea seleccionada, SOLO buscar productos en esa línea
        current_line = context.get("selected_line")

        if current_line:
            # Ya tenemos línea, SOLO buscar producto
            product = self.find_best_product(text, current_line)
            if product and product["confidence"] > 0.25:  # Threshold bajo para productos
                result["entities"]["product"] = product
                result["intent"] = "mention_product"
                result["confidence"] = product["confidence"]
                return result

        # TERCERO: Si NO hay línea, buscar línea de productos
        product_line = self.find_best_product_line(text)
        if product_line and product_line["confidence"] > 0.5:  # Threshold más alto para líneas
            result["entities"]["product_line"] = product_line
            result["intent"] = "mention_product_line"
            result["confidence"] = product_line["confidence"]
            return result

        # CUARTO: Buscar producto en TODAS las líneas (si no encontramos línea específica)
        product = self.find_best_product(text, None)
        if product and product["confidence"] > 0.4:
            result["entities"]["product"] = product
            result["intent"] = "mention_product"
            result["confidence"] = product["confidence"]
            return result

        # QUINTO: Extraer nombre (solo si NO tenemos nada más)
        if not context.get("user_name"):
            name = self.extract_name(text)
            if name:
                result["entities"]["name"] = name
                result["intent"] = "provide_name"
                result["confidence"] = 0.8
                return result

        # SEXTO: Detectar edad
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

content = content.replace(old_analyze, new_analyze)

# Guardar
with open('conversational_nlp.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("[OK] Archivo conversational_nlp.py actualizado!")
print("")
print("Cambios aplicados:")
print("1. Si YA HAY línea seleccionada → SOLO busca productos en esa línea")
print("2. Threshold bajo (0.25) para productos cuando hay contexto")
print("3. Threshold alto (0.5) para líneas cuando NO hay contexto")
print("4. Salida temprana (return) para evitar detecciones múltiples")
print("")
print("Flujo:")
print("  - Saludo → Sale")
print("  - Nombre → Sale")
print("  - SI línea en contexto → Busca SOLO producto → Sale")
print("  - SI NO línea → Busca línea → Sale")
print("")
print("Reinicia el servidor: python main_conversational.py")
