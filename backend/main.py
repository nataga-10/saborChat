from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import json
from sentiment_analyzer import SentimentAnalyzer
from database import Database
import asyncio

app = FastAPI(title="SaborChat API", version="1.0.0")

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

# Modelos de datos
class Comment(BaseModel):
    linea: str  # BebidasSabrositas, ComidaPaLaPancita, PostresAlCielo
    producto: str
    edad: str  # niño, adolescente, adulto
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

# Endpoints

@app.get("/")
async def root():
    return {
        "message": "SaborChat API",
        "version": "1.0.0",
        "docs": "/docs"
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

@app.post("/api/comments", response_model=CommentResponse)
async def create_comment(comment: Comment):
    """Guardar comentario y analizar sentimiento"""
    try:
        # Analizar sentimiento
        sentiment_result = analyzer.analyze_sentiment(comment.comentario)
        
        # Extraer aspectos mencionados
        aspects = analyzer.extract_aspects(comment.comentario)
        
        # Guardar en base de datos
        comment_data = {
            "linea": comment.linea,
            "producto": comment.producto,
            "edad": comment.edad,
            "comentario": comment.comentario,
            "sentimiento": sentiment_result["label"],
            "score": sentiment_result["score"],
            "aspectos": json.dumps(aspects),
            "timestamp": datetime.now().isoformat()
        }
        
        comment_id = db.insert_comment(comment_data)
        
        # Notificar a dashboard en tiempo real
        await manager.broadcast({
            "type": "new_comment",
            "data": {
                "id": comment_id,
                "producto": comment.producto,
                "sentimiento": sentiment_result["label"]
            }
        })
        
        return {
            "id": comment_id,
            **comment_data,
            "aspectos": aspects
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/top-products")
async def get_top_products(limit: int = 5):
    """Obtener productos más pedidos"""
    try:
        results = db.get_top_products(limit)
        return {
            "data": [
                {"producto": row[0], "cantidad": row[1]}
                for row in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/least-products")
async def get_least_products(limit: int = 5):
    """Obtener productos menos pedidos"""
    try:
        results = db.get_least_products(limit)
        return {
            "data": [
                {"producto": row[0], "cantidad": row[1]}
                for row in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/sentiment")
async def get_sentiment_distribution():
    """Obtener distribución de sentimientos"""
    try:
        results = db.get_sentiment_distribution()
        return {
            "data": [
                {"sentimiento": row[0], "cantidad": row[1]}
                for row in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/by-age")
async def get_products_by_age():
    """Obtener productos preferidos por grupo de edad"""
    try:
        results = db.get_products_by_age()
        
        # Organizar por edad
        by_age = {}
        for row in results:
            edad = row[0]
            producto = row[1]
            cantidad = row[2]
            
            if edad not in by_age:
                by_age[edad] = []
            
            by_age[edad].append({
                "producto": producto,
                "cantidad": cantidad
            })
        
        return {"data": by_age}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/negative-comments")
async def get_negative_comments(limit: int = 10):
    """Obtener comentarios negativos recientes"""
    try:
        results = db.get_negative_comments(limit)
        return {
            "data": [
                {
                    "id": row[0],
                    "producto": row[1],
                    "comentario": row[2],
                    "score": row[3],
                    "timestamp": row[4]
                }
                for row in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/trends")
async def get_trends(days: int = 7):
    """Obtener tendencias de los últimos N días"""
    try:
        results = db.get_trends(days)
        return {
            "data": [
                {
                    "fecha": row[0],
                    "total_comentarios": row[1],
                    "sentimiento_promedio": row[2]
                }
                for row in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/wordcloud")
async def get_wordcloud():
    """Obtener palabras más mencionadas"""
    try:
        comments = db.get_all_comments()
        word_freq = analyzer.get_word_frequency([c[0] for c in comments])
        return {"data": word_freq}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/summary")
async def get_summary():
    """Obtener resumen general de estadísticas"""
    try:
        total = db.get_total_comments()
        positive = db.get_positive_percentage()
        top_product = db.get_top_product()
        
        return {
            "total_comentarios": total,
            "porcentaje_positivo": positive,
            "producto_favorito": top_product[0] if top_product else "N/A",
            "ultima_actualizacion": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/comments/all")
async def get_all_comments(limit: int = 100):
    """Obtener todos los comentarios con sentimiento y detalles"""
    try:
        results = db.get_all_comments_detailed(limit)
        return {
            "data": [
                {
                    "id": row[0],
                    "linea": row[1],
                    "producto": row[2],
                    "edad": row[3],
                    "comentario": row[4],
                    "sentimiento": row[5],
                    "score": row[6],
                    "timestamp": row[7]
                }
                for row in results
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/comments/clear")
async def clear_comments():
    """Borrar todos los comentarios (para testing)"""
    try:
        db.clear_all_comments()
        await manager.broadcast({"type": "data_cleared"})
        return {"message": "Todos los comentarios han sido eliminados"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket para actualizaciones en tiempo real"""
    await manager.connect(websocket)
    try:
        while True:
            # Mantener conexión activa
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
