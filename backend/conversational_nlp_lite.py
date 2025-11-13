"""
Versión LITE del módulo NLP - Sin dependencias de modelos externos pesados
Usa solo sklearn y transformaciones básicas
"""
import re
from unidecode import unidecode
from typing import Dict, List, Tuple, Optional
import numpy as np
from difflib import SequenceMatcher
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ConversationalNLPLite:
    def __init__(self):
        """
        Versión LITE - Solo usa TF-IDF para embeddings
        """
        print("[*] Cargando NLP Lite (sin modelos pesados)...")

        # TF-IDF para embeddings básicos
        self.vectorizer = TfidfVectorizer(max_features=384)

        # Catálogo de productos
        self.product_catalog = {
            "BebidasSabrositas": ["Limonada", "Café", "Jugo Hit", "Agua", "Jugo de Mora"],
            "ComidaPaLaPancita": ["Hamburguesa", "Perro Caliente", "Salchipapa", "Arepa Rellena", "Empanada"],
            "PostresAlCielo": ["Brownie con Helado", "Fresas con Crema", "Leche Asada", "Flan de Coco", "Cremoso de Limón"]
        }

        # Pre-entrenar vectorizer con todos los textos
        all_texts = []
        for line in self.product_catalog.keys():
            all_texts.append(self.normalize_text(line))
        for line, products in self.product_catalog.items():
            for product in products:
                all_texts.append(self.normalize_text(product))

        self.vectorizer.fit(all_texts)

        # Patrones para extracción
        self.greeting_patterns = [
            "hola", "buenos dias", "buenas tardes", "buenas noches",
            "saludos", "hey", "holi", "que tal", "que onda"
        ]

        self.name_patterns = [
            r"(?:me llamo|mi nombre es|soy|pueden decirme)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)",
            r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)$",
        ]

        self.age_patterns = {
            "niño": ["niño", "niña", "años", "5", "6", "7", "8", "9", "10", "11"],
            "adolescente": ["adolescente", "teen", "12", "13", "14", "15", "16", "17"],
            "adulto": ["adulto", "adulta", "joven", "18", "19", "20", "25", "30", "35", "40", "45", "50"],
            "tercera_edad": ["mayor", "adulto mayor", "tercera edad", "50", "55", "60", "65", "70", "75", "80"]
        }

        print("[OK] NLP Lite cargado exitosamente")

    def normalize_text(self, text: str) -> str:
        """Normalizar texto: quitar tildes, convertir a minúsculas"""
        text = unidecode(text)
        text = text.lower()
        text = " ".join(text.split())
        return text

    def tokenize(self, text: str) -> Dict:
        """Tokenizar texto básico"""
        tokens = text.split()
        return {
            "text": text,
            "tokens": tokens,
            "num_tokens": len(tokens),
            "normalized": self.normalize_text(text),
            "advanced_tokens": [{"text": token} for token in tokens]
        }

    def get_embedding(self, text: str) -> Dict:
        """Obtener embedding TF-IDF"""
        normalized = self.normalize_text(text)
        embedding = self.vectorizer.transform([normalized]).toarray()[0]

        return {
            "text": text,
            "embedding": embedding.tolist(),
            "dimension": len(embedding),
            "norm": float(np.linalg.norm(embedding))
        }

    def compute_similarity(self, text1: str, text2: str) -> float:
        """Calcular similitud coseno entre dos textos"""
        norm1 = self.normalize_text(text1)
        norm2 = self.normalize_text(text2)

        vec1 = self.vectorizer.transform([norm1]).toarray()
        vec2 = self.vectorizer.transform([norm2]).toarray()

        similarity = cosine_similarity(vec1, vec2)[0][0]
        return float(similarity)

    def detect_greeting(self, text: str) -> bool:
        """Detectar si el texto contiene un saludo"""
        normalized = self.normalize_text(text)
        return any(greeting in normalized for greeting in self.greeting_patterns)

    def extract_name(self, text: str) -> Optional[str]:
        """Extraer nombre de una oración"""
        for pattern in self.name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).capitalize()
        return None

    def find_best_product_line(self, text: str, threshold: float = 0.3) -> Optional[Dict]:
        """Encontrar la línea de productos más similar"""
        normalized_text = self.normalize_text(text)

        best_match = None
        best_score = threshold

        for line in self.product_catalog.keys():
            line_normalized = self.normalize_text(line)

            # Fuzzy matching
            fuzzy_score = SequenceMatcher(None, normalized_text, line_normalized).ratio()

            # Similitud TF-IDF
            tfidf_sim = self.compute_similarity(text, line)

            # Combinar scores
            combined_score = max(fuzzy_score, tfidf_sim)

            if combined_score > best_score:
                best_score = combined_score
                best_match = {
                    "line": line,
                    "confidence": float(combined_score),
                    "method": "tfidf" if tfidf_sim > fuzzy_score else "fuzzy"
                }

        return best_match

    def find_best_product(self, text: str, line: Optional[str] = None, threshold: float = 0.3) -> Optional[Dict]:
        """Encontrar el producto más similar"""
        normalized_text = self.normalize_text(text)

        best_match = None
        best_score = threshold

        # Definir espacio de búsqueda
        if line and line in self.product_catalog:
            products_to_search = [(line, p) for p in self.product_catalog[line]]
        else:
            products_to_search = [
                (l, p)
                for l, prods in self.product_catalog.items()
                for p in prods
            ]

        for prod_line, product in products_to_search:
            product_normalized = self.normalize_text(product)

            # Fuzzy matching
            fuzzy_score = SequenceMatcher(None, normalized_text, product_normalized).ratio()

            # Similitud TF-IDF
            tfidf_sim = self.compute_similarity(text, product)

            # Combinar scores
            combined_score = max(fuzzy_score, tfidf_sim)

            if combined_score > best_score:
                best_score = combined_score
                best_match = {
                    "product": product,
                    "line": prod_line,
                    "confidence": float(combined_score),
                    "similarity_semantic": float(tfidf_sim),
                    "similarity_fuzzy": float(fuzzy_score)
                }

        return best_match

    def extract_age_group(self, text: str) -> Optional[Dict]:
        """Extraer grupo de edad del texto"""
        normalized = self.normalize_text(text)

        # Buscar números explícitos
        numbers = re.findall(r'\b(\d+)\b', text)
        if numbers:
            age = int(numbers[0])
            if age < 12:
                return {"group": "niño", "confidence": 1.0, "extracted_age": age}
            elif age < 18:
                return {"group": "adolescente", "confidence": 1.0, "extracted_age": age}
            elif age < 51:
                return {"group": "adulto", "confidence": 1.0, "extracted_age": age}
            else:
                return {"group": "tercera_edad", "confidence": 1.0, "extracted_age": age}

        # Buscar palabras clave
        for group, keywords in self.age_patterns.items():
            for keyword in keywords:
                if keyword in normalized:
                    return {"group": group, "confidence": 0.8, "keyword": keyword}

        return None

    def analyze_conversation_intent(self, text: str, context: Dict) -> Dict:
        """Analizar la intención del usuario"""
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

        # Si no se detectó nada específico
        if not result["intent"]:
            result["intent"] = "general_comment"
            result["confidence"] = 0.5

        return result


# Test
if __name__ == "__main__":
    nlp = ConversationalNLPLite()

    print("\n=== PRUEBAS NLP LITE ===\n")

    test1 = "Hola! Mi nombre es Sami"
    result1 = nlp.analyze_conversation_intent(test1, {})
    print(f"Entrada: {test1}")
    print(f"Intención: {result1['intent']}")
    print(f"Nombre: {result1['entities'].get('name')}")
    print("-" * 60)

    test2 = "estuve en bedidassabrositas"
    result2 = nlp.analyze_conversation_intent(test2, {})
    print(f"Entrada: {test2}")
    print(f"Línea: {result2['entities'].get('product_line')}")
    print("-" * 60)
