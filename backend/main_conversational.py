from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
import json
from sentiment_analyzer import SentimentAnalyzer
from database import Database
from conversational_nlp import ConversationalNLP
import asyncio

app = FastAPI(title="SaborChat API - Conversacional", version="2.0.0")

# Configurar CORS para permitir requests desde React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica tu dominio de Vercel
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar servicios
db = Database()
analyzer = SentimentAnalyzer()
conversational_nlp = ConversationalNLP()

# Modelos de datos
class Comment(BaseModel):
    linea: str  # BebidasSabrositas, ComidaPaLaPancita, PostresAlCielo
    producto: str
    edad: str  # niño, adolescente, adulto, tercera_edad
    comentario: str

class CommentResponse(BaseModel):
    id: int
    linea: str
    producto: str
    edad: str
    comentario: str
    sentimiento: str
    score: float
    aspectos: dict
    timestamp: str

class ConversationalMessage(BaseModel):
    message: str
    context: Optional[Dict] = {}

# WebSocket para actualizaciones en tiempo real
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# ========== ENDPOINTS BÁSICOS ==========

@app.get("/")
async def root():
    return {
        "message": "SaborChat API Conversacional",
        "version": "2.0.0",
        "docs": "/docs",
        "features": ["NLP", "Embeddings", "Similitud Semántica", "Extracción de Entidades"]
    }

@app.get("/api/products")
async def get_products():
    """Obtener lista de productos organizados por línea"""
    products = {
        "BebidasSabrositas": [
            "Limonada",
            "Café",
            "Jugo Hit",
            "Agua",
            "Jugo de Mora"
        ],
        "ComidaPaLaPancita": [
            "Hamburguesa",
            "Perro Caliente",
            "Salchipapa",
            "Arepa Rellena",
            "Empanada"
        ],
        "PostresAlCielo": [
            "Brownie con Helado",
            "Fresas con Crema",
            "Leche Asada",
            "Flan de Coco",
            "Cremoso de Limón"
        ]
    }
    return products

# ========== ENDPOINTS CONVERSACIONALES (NLP AVANZADO) ==========

@app.post("/api/conversation/analyze")
async def analyze_message(msg: ConversationalMessage):
    """
    Analizar un mensaje conversacional usando NLP avanzado
    Retorna: intenciones, entidades extraídas, tokenización, embeddings

    Ejemplo de uso:
    POST /api/conversation/analyze
    {
        "message": "Hola! Mi nombre es Sami",
        "context": {}
    }
    """
    try:
        # Análisis de intención y entidades
        analysis = conversational_nlp.analyze_conversation_intent(
            msg.message,
            msg.context
        )

        # Tokenización detallada
        tokenization = conversational_nlp.tokenize(msg.message)

        # Embedding del mensaje
        embedding_info = conversational_nlp.get_embedding(msg.message)

        # Construir respuesta del bot basada en el análisis
        bot_response = generate_bot_response(analysis, msg.context)

        return {
            "success": True,
            "user_message": msg.message,
            "bot_response": bot_response,
            "nlp_analysis": {
                "intent": analysis["intent"],
                "confidence": analysis["confidence"],
                "entities": analysis["entities"],
                "normalized_text": analysis["normalized"]
            },
            "tokenization": {
                "tokens": tokenization["tokens"],
                "num_tokens": tokenization["num_tokens"],
                "normalized": tokenization["normalized"],
                "advanced_tokens": tokenization["advanced_tokens"][:10]  # Primeros 10
            },
            "embedding": {
                "dimension": embedding_info["dimension"],
                "norm": round(embedding_info["norm"], 3)
            }
        }
    except Exception as e:
        print(f"Error en análisis: {e}")
        raise HTTPException(status_code=500, detail=f"Error en análisis: {str(e)}")

@app.post("/api/conversation/similarity")
async def compute_similarity(text1: str, text2: str):
    """
    Calcular similitud semántica entre dos textos usando embeddings
    """
    try:
        similarity = conversational_nlp.compute_similarity(text1, text2)
        return {
            "text1": text1,
            "text2": text2,
            "similarity": round(similarity, 4),
            "percentage": f"{round(similarity * 100, 1)}%",
            "interpretation": "alta" if similarity > 0.7 else "media" if similarity > 0.4 else "baja"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def generate_bot_response(analysis: Dict, context: Dict) -> str:
    """
    Generar respuesta del bot basada en el análisis NLP - VERSION IMPRESIONANTE
    """
    intent = analysis["intent"]
    entities = analysis["entities"]

    # Obtener nombre del usuario del contexto
    user_name = context.get("user_name", "")

    if intent == "greeting":
        if user_name:
            return f"[HI] ¡Hola de nuevo, {user_name}! [:)]"
        else:
            return "[HI] ¡Hola! Me encantaría conocerte mejor. ¿Cuál es tu nombre?"

    elif intent == "provide_name":
        name = entities.get("name")
        if name:
            return f"[*] ¡Encantado de conocerte, **{name}**! Ahora cuéntame, ¿en cuál de nuestras líneas de productos estuviste? Tenemos **BebidasSabrositas**, **ComidaPaLaPancita** o **PostresAlCielo**."
        else:
            return "No pude captar tu nombre. ¿Podrías decirme cómo te llamas?"

    elif intent == "mention_product_line":
        line_info = entities.get("product_line")
        if line_info:
            line = line_info["line"]
            confidence = line_info["confidence"]
            user_wrote = line_info.get("user_wrote", "")
            detected = line_info.get("detected", line)

            # Verificar si hubo corrección
            user_normalized = user_wrote.lower().replace(" ", "")
            detected_normalized = detected.lower().replace(" ", "")

            if user_normalized != detected_normalized and user_wrote:
                # Hubo corrección - MOSTRARLA de forma impresionante
                return f"[>>] **¡WOW!** Escribiste '**{user_wrote}**' y detecté **{detected}** (confianza: **{round(confidence*100, 1)}%**)\n\n[ABC] Corrección automática aplicada gracias a PLN\n[BRAIN] Similitud semántica: {round(line_info.get('similarity_score', 0)*100, 1)}%\n\n¿Qué producto específico probaste?"
            else:
                return f"[>>] ¡Perfecto! Detecté **{line}** (confianza: **{round(confidence*100, 1)}%**). ¿Qué producto específico probaste?"
        else:
            return "No estoy seguro de qué línea mencionaste. ¿Podrías decirme si fue **BebidasSabrositas**, **ComidaPaLaPancita** o **PostresAlCielo**?"

    elif intent == "mention_product":
        product_info = entities.get("product")
        if product_info:
            product = product_info["product"]
            confidence = product_info["confidence"]
            user_wrote = product_info.get("user_wrote", "")
            detected = product_info.get("detected", product)

            # Verificar si hubo corrección
            user_normalized = user_wrote.lower().replace(" ", "")
            detected_normalized = detected.lower().replace(" ", "")

            if user_normalized != detected_normalized and user_wrote and user_wrote.strip():
                # Hubo corrección - MOSTRARLA
                return f"[>>] **¡Increíble!** Escribiste '**{user_wrote}**' y detecté **{product}** (confianza: **{round(confidence*100, 1)}%**)\n\n[ABC] Corrección automática por PLN\n[BRAIN] Similitud: {round(product_info.get('similarity_semantic', 0)*100, 1)}% semántica, {round(product_info.get('similarity_fuzzy', 0)*100, 1)}% fuzzy\n\nPara entender mejor tus preferencias, ¿podrías decirme tu edad aproximada?"
            else:
                return f"[>>] ¡Genial! **{product}** es una excelente elección (confianza: **{round(confidence*100, 1)}%**). Para entender mejor tus preferencias, ¿podrías decirme tu edad aproximada?"
        else:
            return "No pude identificar el producto. ¿Podrías especificar cuál fue?"

    elif intent == "provide_age":
        age_info = entities.get("age")
        if age_info:
            group = age_info["group"]
            age_labels = {
                "niño": "Niño/a",
                "adolescente": "Adolescente",
                "adulto": "Adulto/a",
                "tercera_edad": "Tercera Edad"
            }
            extracted_age = age_info.get("extracted_age", "")
            if extracted_age:
                return f"[>>] Perfecto! Detecté **{extracted_age} años** -> Grupo: **{age_labels[group]}**. Ahora cuéntame, ¿qué te pareció el producto? Puedes hablar sobre el sabor, el precio, el tamaño, la presentación, o lo que quieras [:)]"
            else:
                return f"[>>] Perfecto, grupo de edad: **{age_labels[group]}**. Ahora cuéntame, ¿qué te pareció el producto? Puedes hablar sobre el sabor, el precio, el tamaño, la presentación, o lo que quieras [:)]"
        else:
            return "No pude determinar tu grupo de edad. ¿Podrías decirme tu edad aproximada?"

    elif intent == "general_comment":
        return "Entiendo que estás compartiendo tu opinión. ¿Podrías ser más específico para ayudarte mejor?"

    else:
        return "¿En qué puedo ayudarte? [?]"