"""
Script para arreglar los problemas de detección de NLP
"""
import re

print("Arreglando conversational_nlp.py...")

with open('conversational_nlp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Agregar más patrones de saludo
old_greetings = '''        self.greeting_patterns = [
            "hola", "buenos dias", "buenas tardes", "buenas noches",
            "saludos", "hey", "holi", "que tal", "que onda"
        ]'''

new_greetings = '''        self.greeting_patterns = [
            "hola", "buenos dias", "buenas tardes", "buenas noches",
            "saludos", "hey", "holi", "que tal", "que onda",
            "buenas", "buen dia", "carnal", "wey", "brother",
            "ey", "hi", "hello", "sup", "que pasa"
        ]'''

content = content.replace(old_greetings, new_greetings)

# 2. Mejorar patrones de nombres y agregar lista de verbos a excluir
old_name_patterns = '''        self.name_patterns = [
            r"(?:me llamo|mi nombre es|soy|pueden decirme)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)",
            r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)$",  # Solo un nombre
        ]'''

new_name_patterns = '''        # Verbos comunes a excluir de nombres
        self.common_verbs = [
            "estuve", "fui", "probe", "tome", "comi", "bebi",
            "quiero", "necesito", "tengo", "soy", "estoy", "vi", "voy"
        ]

        self.name_patterns = [
            r"(?:me llamo|mi nombre es|mi nombre|llamo|soy)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)",
        ]'''

content = content.replace(old_name_patterns, new_name_patterns)

# 3. Mejorar extract_name para no capturar verbos
old_extract_name = '''    def extract_name(self, text: str) -> Optional[str]:
        """
        Extraer nombre de una oración
        Ejemplos: "Mi nombre es Juan", "Soy María", "Me llamo Pedro"
        """
        # Probar cada patrón
        for pattern in self.name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).capitalize()

        # Si no coincide con patrones, intentar extraer con spaCy
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ == "PER":  # Persona
                    return ent.text.capitalize()

        return None'''

new_extract_name = '''    def extract_name(self, text: str) -> Optional[str]:
        """
        Extraer nombre de una oración
        Ejemplos: "Mi nombre es Juan", "Soy María", "Me llamo Pedro"
        """
        # Probar cada patrón
        for pattern in self.name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip().capitalize()
                # NO extraer si es un verbo común
                if self.normalize_text(name.split()[0]) not in self.common_verbs:
                    return name

        # Si no coincide con patrones, intentar extraer con spaCy
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ == "PER":  # Persona
                    name = ent.text.capitalize()
                    # NO extraer si es un verbo
                    if self.normalize_text(name.split()[0]) not in self.common_verbs:
                        return name

        return None'''

content = content.replace(old_extract_name, new_extract_name)

# 4. Bajar threshold de similitud para líneas de productos
content = content.replace(
    'def find_best_product_line(self, text: str, threshold: float = 0.5)',
    'def find_best_product_line(self, text: str, threshold: float = 0.3)'
)

# 5. Bajar threshold para productos
content = content.replace(
    'def find_best_product(self, text: str, line: Optional[str] = None, threshold: float = 0.4)',
    'def find_best_product(self, text: str, line: Optional[str] = None, threshold: float = 0.25)'
)

# 6. Mejorar lógica de prioridad en analyze_conversation_intent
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

        # Extraer nombre
        name = self.extract_name(text)
        if name:
            result["entities"]["name"] = name
            if not result["intent"]:
                result["intent"] = "provide_name"
                result["confidence"] = 0.9

        # Detectar línea de productos
        product_line = self.find_best_product_line(text)
        if product_line:
            result["entities"]["product_line"] = product_line
            if not result["intent"]:
                result["intent"] = "mention_product_line"
                result["confidence"] = product_line["confidence"]

        # Detectar producto específico
        current_line = context.get("selected_line")
        product = self.find_best_product(text, current_line)
        if product:
            result["entities"]["product"] = product
            if not result["intent"]:
                result["intent"] = "mention_product"
                result["confidence"] = product["confidence"]

        # Detectar edad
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

        # PRIMERO: Detectar línea de productos (más específico)
        product_line = self.find_best_product_line(text)
        if product_line:
            result["entities"]["product_line"] = product_line
            if not result["intent"]:
                result["intent"] = "mention_product_line"
                result["confidence"] = product_line["confidence"]

        # SEGUNDO: Detectar producto específico
        current_line = context.get("selected_line")
        product = self.find_best_product(text, current_line)
        if product:
            result["entities"]["product"] = product
            if not result["intent"]:
                result["intent"] = "mention_product"
                result["confidence"] = product["confidence"]

        # TERCERO: Extraer nombre (solo si NO tenemos productos y NO hay nombre en contexto)
        if not context.get("user_name") and not result["entities"].get("product_line") and not result["entities"].get("product"):
            name = self.extract_name(text)
            if name:
                result["entities"]["name"] = name
                if not result["intent"]:
                    result["intent"] = "provide_name"
                    result["confidence"] = 0.9

        # CUARTO: Detectar edad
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

content = content.replace(old_analyze, new_analyze)

# Guardar
with open('conversational_nlp.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("[OK] Archivo conversational_nlp.py arreglado!")
print("")
print("Cambios aplicados:")
print("1. Agregados saludos: 'carnal', 'buenas', 'wey', 'brother', etc.")
print("2. Excluidos verbos de extracción de nombres: 'estuve', 'fui', 'probe', etc.")
print("3. Threshold de líneas: 0.5 -> 0.3 (detecta 'bebidassabrositass')")
print("4. Threshold de productos: 0.4 -> 0.25 (más tolerante)")
print("5. Prioridad: Productos ANTES que nombres")
print("")
print("Reinicia el servidor: python main_conversational.py")
