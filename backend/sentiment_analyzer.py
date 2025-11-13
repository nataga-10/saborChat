from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from collections import Counter
import re
import os

class SentimentAnalyzer:
    def __init__(self):
        """
        Inicializar analizador de sentimiento usando PySentimiento
        Usa el modelo BETO (BERT en español)
        """
        # Token de Hugging Face (opcional, pero recomendado para acceso completo)
        # Puedes obtenerlo gratis en: https://huggingface.co/settings/tokens
        hf_token = os.getenv("HUGGINGFACE_TOKEN", None)
        
        try:
            # Modelo de PySentimiento para análisis de sentimiento en español
            model_name = "finiteautomata/beto-sentiment-analysis"
            
            print("Cargando modelo de sentimiento...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                token=hf_token
            )
            self.model = AutoModelForSequenceClassification.from_pretrained(
                model_name,
                token=hf_token
            )
            print("[OK] Modelo cargado exitosamente")
            
        except Exception as e:
            print(f"[!] Error cargando modelo principal: {e}")
            print("Usando modelo alternativo...")
            # Fallback a modelo más simple
            model_name = "nlptown/bert-base-multilingual-uncased-sentiment"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        
        # Palabras clave para aspectos
        self.aspect_keywords = {
            "sabor": ["sabor", "sabe", "delicioso", "rico", "sabroso", "dulce", "salado", "amargo", "ácido"],
            "precio": ["precio", "caro", "barato", "económico", "costoso", "valor"],
            "tamaño": ["tamaño", "porción", "grande", "pequeño", "cantidad"],
            "temperatura": ["caliente", "frío", "tibio", "helado", "temperatura"],
            "servicio": ["servicio", "atención", "rápido", "lento", "amable"],
            "presentación": ["presentación", "bonito", "feo", "limpio", "sucio"],
            "calidad": ["calidad", "fresco", "viejo", "bueno", "malo"]
        }
    
    def analyze_sentiment(self, text: str) -> dict:
        """
        Analizar el sentimiento de un texto con detalles de PLN
        Returns: {"label": "positivo/negativo/neutral", "score": 0.0-1.0, "tokens": [...], "embedding_dim": int}
        """
        try:
            # Tokenizar
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            
            # Obtener tokens (decodificados para visualización)
            tokens = self.tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
            num_tokens = len(tokens)
            
            # Predecir
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
                
                # Obtener embeddings del último hidden state
                # Para BERT, la dimensión de embeddings es típicamente 768
                embedding_dim = outputs.logits.shape[-1]  # Dimensión de salida
            
            # Interpretar resultados
            scores = predictions[0].tolist()
            labels = ["negativo", "neutral", "positivo"]
            
            # Obtener la predicción con mayor probabilidad
            max_idx = scores.index(max(scores))
            
            # Análisis detallado de palabras clave
            keywords_found = self._extract_sentiment_keywords(text)
            
            return {
                "label": labels[max_idx],
                "score": round(scores[max_idx], 3),
                "all_scores": {
                    "negativo": round(scores[0], 3),
                    "neutral": round(scores[1], 3) if len(scores) > 2 else 0,
                    "positivo": round(scores[-1], 3)
                },
                "num_tokens": num_tokens,
                "tokens_sample": tokens[:10] if len(tokens) > 10 else tokens,  # Primeros 10 tokens
                "embedding_dim": 768,  # BERT-base dimension
                "keywords_sentiment": keywords_found
            }
        
        except Exception as e:
            print(f"Error en análisis: {e}")
            # Análisis simple como fallback
            return self._simple_sentiment_analysis(text)
    
    def _extract_sentiment_keywords(self, text: str) -> dict:
        """Extraer palabras clave de sentimiento del texto"""
        text_lower = text.lower()
        
        positive_keywords = []
        negative_keywords = []
        
        positive_words = ["bueno", "excelente", "delicioso", "rico", "perfecto", "genial", 
                         "increíble", "encanta", "love", "hermoso", "maravilloso", "fresco",
                         "sabroso", "agradable", "fantástico", "espectacular"]
        negative_words = ["malo", "horrible", "feo", "terrible", "pésimo", "desagradable",
                         "no me gusta", "odio", "asqueroso", "frío", "seco", "viejo",
                         "dulce" , "salado", "amargo", "grasoso", "lento"]
        
        for word in positive_words:
            if word in text_lower:
                positive_keywords.append(word)
        
        for word in negative_words:
            if word in text_lower:
                negative_keywords.append(word)
        
        return {
            "positivas": positive_keywords,
            "negativas": negative_keywords
        }
    
    def _simple_sentiment_analysis(self, text: str) -> dict:
        """Análisis de sentimiento simple basado en palabras clave (fallback)"""
        text_lower = text.lower()
        
        positive_words = ["bueno", "excelente", "delicioso", "rico", "perfecto", "genial", 
                         "increíble", "me encanta", "love", "hermoso", "maravilloso"]
        negative_words = ["malo", "horrible", "feo", "terrible", "pésimo", "desagradable",
                         "no me gusta", "odio", "asqueroso", "asqueroso"]
        
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if pos_count > neg_count:
            return {"label": "positivo", "score": 0.8}
        elif neg_count > pos_count:
            return {"label": "negativo", "score": 0.8}
        else:
            return {"label": "neutral", "score": 0.6}
    
    def extract_aspects(self, text: str) -> dict:
        """
        Extraer aspectos mencionados en el comentario
        Returns: {"sabor": True, "precio": False, ...}
        """
        text_lower = text.lower()
        aspects_found = {}
        
        for aspect, keywords in self.aspect_keywords.items():
            found = any(keyword in text_lower for keyword in keywords)
            aspects_found[aspect] = found
        
        return aspects_found
    
    def get_word_frequency(self, texts: list, top_n: int = 20) -> dict:
        """
        Obtener las palabras más frecuentes en los comentarios
        Returns: {"palabra": frecuencia, ...}
        """
        # Palabras a ignorar (stopwords en español)
        stopwords = {
            "el", "la", "de", "que", "y", "a", "en", "un", "ser", "se", "no", "haber",
            "por", "con", "su", "para", "como", "estar", "tener", "le", "lo", "todo",
            "pero", "más", "hacer", "o", "poder", "decir", "este", "ir", "otro", "ese",
            "si", "me", "ya", "ver", "porque", "dar", "cuando", "él", "muy", "sin",
            "vez", "mucho", "saber", "qué", "sobre", "mi", "alguno", "mismo", "yo",
            "también", "hasta", "año", "dos", "querer", "entre", "así", "primero",
            "desde", "grande", "eso", "ni", "nos", "llegar", "pasar", "tiempo", "ella",
            "sí", "día", "uno", "bien", "poco", "deber", "entonces", "poner", "cosa",
            "tanto", "hombre", "parecer", "nuestro", "tan", "donde", "ahora", "parte",
            "después", "vida", "quedar", "siempre", "creer", "hablar", "llevar", "dejar",
            "nada", "cada", "seguir", "menos", "nuevo", "encontrar", "algo", "solo",
            "decir", "estos", "trabajar", "sólo", "aquí", "casa", "mundo", "tal",
            "vez", "nosotros", "ciudad", "tú", "estado", "tal", "fue", "es", "era",
            "está", "muy", "del", "los", "las", "una", "unos", "unas", "al", "estaba",
            "estoy", "esta", "son", "fue", "eres", "he", "ha", "han", "has", "soy"
        }
        
        all_words = []
        for text in texts:
            # Limpiar y tokenizar
            text_clean = re.sub(r'[^\w\s]', '', text.lower())
            words = text_clean.split()
            # Filtrar stopwords y palabras cortas
            words = [w for w in words if w not in stopwords and len(w) > 3]
            all_words.extend(words)
        
        # Contar frecuencias
        word_freq = Counter(all_words)
        
        # Retornar top N
        return dict(word_freq.most_common(top_n))

# Test del módulo
if __name__ == "__main__":
    analyzer = SentimentAnalyzer()
    
    # Pruebas
    test_comments = [
        "La hamburguesa estaba deliciosa, me encantó el sabor",
        "El jugo estaba muy dulce, no me gustó para nada",
        "El brownie estaba normal, ni bueno ni malo",
        "Excelente servicio y la comida perfecta"
    ]
    
    print("\n=== PRUEBAS DE ANÁLISIS DE SENTIMIENTO ===\n")
    for comment in test_comments:
        result = analyzer.analyze_sentiment(comment)
        aspects = analyzer.extract_aspects(comment)
        print(f"Comentario: {comment}")
        print(f"Sentimiento: {result['label']} (confianza: {result['score']})")
        print(f"Aspectos: {aspects}")
        print("-" * 80)
