"""
Módulo de PLN Conversacional para SaborChat
Incluye: Tokenización, Embeddings, Similitud Semántica, Extracción de Entidades
"""
from sentence_transformers import SentenceTransformer
import spacy
import re
from unidecode import unidecode
from typing import Dict, List, Tuple, Optional
import numpy as np
from difflib import SequenceMatcher

class ConversationalNLP:
    def __init__(self):
        """
        Inicializar módulo de NLP conversacional
        """
        print("[*] Cargando modelo de embeddings...")
        print("[*] (Esto puede tardar 2-3 minutos en la primera vez)")
        # Modelo multilingüe para embeddings semánticos
        try:
            self.embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            print("[OK] Modelo de embeddings inicializado")
        except Exception as e:
            print(f"[ERROR] No se pudo cargar el modelo de embeddings: {e}")
            raise

        # Intentar cargar spaCy en español
        try:
            self.nlp = spacy.load("es_core_news_sm")
            print("[OK] spaCy cargado exitosamente")
        except:
            print("[!] spaCy no disponible, usando análisis básico")
            self.nlp = None

        # Catálogo de productos
        self.product_catalog = {
            "BebidasSabrositas": ["Limonada", "Café", "Jugo Hit", "Agua", "Jugo de Mora"],
            "ComidaPaLaPancita": ["Hamburguesa", "Perro Caliente", "Salchipapa", "Arepa Rellena", "Empanada"],
            "PostresAlCielo": ["Brownie con Helado", "Fresas con Crema", "Leche Asada", "Flan de Coco", "Cremoso de Limón"]
        }

        # Pre-calcular embeddings de productos
        print("[*] Pre-calculando embeddings de productos...")
        self._precompute_product_embeddings()
        print("[OK] Embeddings pre-calculados correctamente")

        # Patrones para extracción de información
        self.greeting_patterns = [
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
        ]

        # Verbos comunes a excluir de nombres
        self.common_verbs = [
            "estuve", "fui", "probe", "tome", "comi", "bebi",
            "quiero", "necesito", "tengo", "soy", "estoy", "vi", "voy"
        ]

        self.name_patterns = [
            r"(?:me llamo|mi nombre es|mi nombre|llamo|soy)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)",
        ]

        self.age_patterns = {
            "niño": ["niño", "niña", "años", "5", "6", "7", "8", "9", "10", "11"],
            "adolescente": ["adolescente", "teen", "12", "13", "14", "15", "16", "17"],
            "adulto": ["adulto", "adulta", "joven", "18", "19", "20", "25", "30", "35", "40", "45", "50"],
            "tercera_edad": ["mayor", "adulto mayor", "tercera edad", "50", "55", "60", "65", "70", "75", "80"]
        }

    def _precompute_product_embeddings(self):
        """Pre-calcular embeddings de todos los productos para comparación rápida"""
        self.product_embeddings = {}

        # Embeddings para líneas de productos
        for line in self.product_catalog.keys():
            self.product_embeddings[line] = {
                'embedding': self.embedding_model.encode(self.normalize_text(line)),
                'normalized': self.normalize_text(line)
            }

        # Embeddings para productos individuales
        for line, products in self.product_catalog.items():
            for product in products:
                key = f"{line}:{product}"
                self.product_embeddings[key] = {
                    'embedding': self.embedding_model.encode(self.normalize_text(product)),
                    'normalized': self.normalize_text(product),
                    'line': line
                }

    def normalize_text(self, text: str) -> str:
        """
        Normalizar texto: quitar tildes, convertir a minúsculas
        """
        # Quitar tildes
        text = unidecode(text)
        # Minúsculas
        text = text.lower()
        # Quitar espacios extras
        text = " ".join(text.split())
        return text

    def tokenize(self, text: str) -> Dict:
        """
        Tokenizar texto y retornar análisis detallado
        """
        tokens = text.split()

        # Tokenización avanzada con spaCy si está disponible
        if self.nlp:
            doc = self.nlp(text)
            advanced_tokens = [
                {
                    "text": token.text,
                    "lemma": token.lemma_,
                    "pos": token.pos_,  # Part of Speech
                    "is_stop": token.is_stop,
                    "is_alpha": token.is_alpha
                }
                for token in doc
            ]
        else:
            advanced_tokens = [{"text": token} for token in tokens]

        return {
            "text": text,
            "tokens": tokens,
            "num_tokens": len(tokens),
            "advanced_tokens": advanced_tokens,
            "normalized": self.normalize_text(text)
        }

    def get_embedding(self, text: str) -> Dict:
        """
        Obtener embedding vectorial del texto
        """
        embedding = self.embedding_model.encode(text)

        return {
            "text": text,
            "embedding": embedding.tolist(),
            "dimension": len(embedding),
            "norm": float(np.linalg.norm(embedding))
        }

    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Calcular similitud coseno entre dos textos
        """
        emb1 = self.embedding_model.encode(text1)
        emb2 = self.embedding_model.encode(text2)

        # Similitud coseno
        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        return float(similarity)

    def detect_greeting(self, text: str) -> bool:
        """
        Detectar si el texto contiene un saludo
        """
        normalized = self.normalize_text(text)
        return any(greeting in normalized for greeting in self.greeting_patterns)

    def extract_name(self, text: str) -> Optional[str]:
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
                    name = " ".join(word.capitalize() for word in ent.text.split())
                    # NO extraer si es un verbo
                    if self.normalize_text(name.split()[0]) not in self.common_verbs:
                        return name

        return None

    def find_best_product_line(self, text: str, threshold: float = 0.3) -> Optional[Dict]:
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

        return best_match

    def find_best_product(self, text: str, line: Optional[str] = None, threshold: float = 0.25) -> Optional[Dict]:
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

        return best_match

    def extract_age_group(self, text: str) -> Optional[Dict]:
        """
        Extraer grupo de edad del texto
        """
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
        return result