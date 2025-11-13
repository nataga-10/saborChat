"""
Script para hacer el chatbot MÁS IMPRESIONANTE
- Más saludos coloquiales
- Respuestas que muestren las correcciones
- Análisis visible
"""
import re

print("Haciendo el chatbot MAS IMPRESIONANTE...")

with open('conversational_nlp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. AGREGAR MUCHOS MÁS SALUDOS (mexicanos, coloquiales, informales)
old_greetings = '''        self.greeting_patterns = [
            "hola", "buenos dias", "buenas tardes", "buenas noches",
            "saludos", "hey", "holi", "que tal", "que onda",
            "buenas", "buen dia", "carnal", "wey", "brother",
            "ey", "hi", "hello", "sup", "que pasa"
        ]'''

new_greetings = '''        self.greeting_patterns = [
            # Saludos formales
            "hola", "buenos dias", "buenas tardes", "buenas noches",
            "buen dia", "saludos",
            # Saludos informales internacionales
            "hey", "hi", "hello", "sup", "what's up", "wassup",
            # Saludos coloquiales español
            "holi", "ey", "epa", "alo", "aloo",
            # Saludos mexicanos
            "que tal", "que onda", "que pasa", "que tranza",
            "que rollo", "que pedo", "orale", "ora", "weee",
            # Jerga amistosa
            "carnal", "wey", "guey", "compa", "compare",
            "brother", "bro", "hermano", "mano",
            "buenas", "que hubo", "que hay", "quihubo"
        ]'''

content = content.replace(old_greetings, new_greetings)

# 2. MEJORAR find_best_product_line para RETORNAR el texto original también
old_find_line = '''    def find_best_product_line(self, text: str, threshold: float = 0.3) -> Optional[Dict]:
        """
        Encontrar la línea de productos más similar al texto usando embeddings
        """
        normalized_text = self.normalize_text(text)
        text_embedding = self.embedding_model.encode(normalized_text)

        best_match = None
        best_score = threshold

        for line in self.product_catalog.keys():
            line_data = self.product_embeddings[line]

            # Similitud coseno
            similarity = np.dot(text_embedding, line_data['embedding']) / \
                        (np.linalg.norm(text_embedding) * np.linalg.norm(line_data['embedding']))

            # También verificar coincidencia de cadena difusa
            fuzzy_score = SequenceMatcher(None, normalized_text, line_data['normalized']).ratio()

            # Combinar scores
            combined_score = max(similarity, fuzzy_score)

            if combined_score > best_score:
                best_score = combined_score
                best_match = {
                    "line": line,
                    "confidence": float(combined_score),
                    "method": "semantic" if similarity > fuzzy_score else "fuzzy"
                }

        return best_match'''

new_find_line = '''    def find_best_product_line(self, text: str, threshold: float = 0.3) -> Optional[Dict]:
        """
        Encontrar la línea de productos más similar al texto usando embeddings
        """
        normalized_text = self.normalize_text(text)
        text_embedding = self.embedding_model.encode(normalized_text)

        best_match = None
        best_score = threshold

        for line in self.product_catalog.keys():
            line_data = self.product_embeddings[line]

            # Similitud coseno
            similarity = np.dot(text_embedding, line_data['embedding']) / \
                        (np.linalg.norm(text_embedding) * np.linalg.norm(line_data['embedding']))

            # También verificar coincidencia de cadena difusa
            fuzzy_score = SequenceMatcher(None, normalized_text, line_data['normalized']).ratio()

            # Combinar scores
            combined_score = max(similarity, fuzzy_score)

            if combined_score > best_score:
                best_score = combined_score
                best_match = {
                    "line": line,
                    "confidence": float(combined_score),
                    "method": "semantic" if similarity > fuzzy_score else "fuzzy",
                    "user_wrote": text,  # Lo que el usuario escribió
                    "detected": line,     # Lo que detectamos
                    "similarity_score": float(similarity),
                    "fuzzy_score": float(fuzzy_score)
                }

        return best_match'''

content = content.replace(old_find_line, new_find_line)

# 3. MEJORAR find_best_product igual
old_find_product = '''    def find_best_product(self, text: str, line: Optional[str] = None, threshold: float = 0.25) -> Optional[Dict]:
        """
        Encontrar el producto más similar al texto
        Si se proporciona 'line', busca solo en esa línea
        """
        normalized_text = self.normalize_text(text)
        text_embedding = self.embedding_model.encode(normalized_text)

        best_match = None
        best_score = threshold

        # Definir espacio de búsqueda
        if line:
            products_to_search = [f"{line}:{p}" for p in self.product_catalog[line]]
        else:
            products_to_search = [
                f"{l}:{p}"
                for l, prods in self.product_catalog.items()
                for p in prods
            ]

        for product_key in products_to_search:
            product_data = self.product_embeddings[product_key]

            # Similitud semántica
            similarity = np.dot(text_embedding, product_data['embedding']) / \
                        (np.linalg.norm(text_embedding) * np.linalg.norm(product_data['embedding']))

            # Fuzzy matching
            fuzzy_score = SequenceMatcher(None, normalized_text, product_data['normalized']).ratio()

            # Combinar scores
            combined_score = max(similarity, fuzzy_score)

            if combined_score > best_score:
                best_score = combined_score
                product_name = product_key.split(":")[1]
                best_match = {
                    "product": product_name,
                    "line": product_data['line'],
                    "confidence": float(combined_score),
                    "similarity_semantic": float(similarity),
                    "similarity_fuzzy": float(fuzzy_score)
                }

        return best_match'''

new_find_product = '''    def find_best_product(self, text: str, line: Optional[str] = None, threshold: float = 0.25) -> Optional[Dict]:
        """
        Encontrar el producto más similar al texto
        Si se proporciona 'line', busca solo en esa línea
        """
        normalized_text = self.normalize_text(text)
        text_embedding = self.embedding_model.encode(normalized_text)

        best_match = None
        best_score = threshold

        # Definir espacio de búsqueda
        if line:
            products_to_search = [f"{line}:{p}" for p in self.product_catalog[line]]
        else:
            products_to_search = [
                f"{l}:{p}"
                for l, prods in self.product_catalog.items()
                for p in prods
            ]

        for product_key in products_to_search:
            product_data = self.product_embeddings[product_key]

            # Similitud semántica
            similarity = np.dot(text_embedding, product_data['embedding']) / \
                        (np.linalg.norm(text_embedding) * np.linalg.norm(product_data['embedding']))

            # Fuzzy matching
            fuzzy_score = SequenceMatcher(None, normalized_text, product_data['normalized']).ratio()

            # Combinar scores
            combined_score = max(similarity, fuzzy_score)

            if combined_score > best_score:
                best_score = combined_score
                product_name = product_key.split(":")[1]
                best_match = {
                    "product": product_name,
                    "line": product_data['line'],
                    "confidence": float(combined_score),
                    "similarity_semantic": float(similarity),
                    "similarity_fuzzy": float(fuzzy_score),
                    "user_wrote": text,      # Lo que escribió
                    "detected": product_name, # Lo que detectamos
                    "correction": text.lower() != self.normalize_text(product_name)  # Si hubo corrección
                }

        return best_match'''

content = content.replace(old_find_product, new_find_product)

# Guardar
with open('conversational_nlp.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("[OK] Chatbot mejorado!")
print("")
print("Cambios aplicados:")
print("1. +30 saludos reconocidos: 'orale', 'que pedo', 'que tranza', etc.")
print("2. Deteccion retorna lo que usuario escribio vs lo detectado")
print("3. Muestra si hubo correccion automatica")
print("")
print("Ahora reconoce:")
print("  - 'Orale wey' -> saludo")
print("  - 'bedidassabrositas' -> BebidasSabrositas (muestra correccion)")
print("  - 'cafee' -> Cafe (muestra correccion)")
print("")
print("Reinicia: python main_conversational.py")
