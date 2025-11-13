import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Tuple

class Database:
    def __init__(self, db_path: str = "saborchat.db"):
        """
        Inicializar conexión a base de datos
        En producción, cambiar a PostgreSQL
        """
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Crear conexión a la base de datos"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Para acceder por nombre de columna
        return conn
    
    def init_database(self):
        """Crear tablas si no existen"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                linea TEXT NOT NULL,
                producto TEXT NOT NULL,
                edad TEXT NOT NULL,
                comentario TEXT NOT NULL,
                sentimiento TEXT NOT NULL,
                score REAL NOT NULL,
                aspectos TEXT,
                timestamp TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Crear índices para mejorar performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_producto ON comments(producto)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sentimiento ON comments(sentimiento)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_edad ON comments(edad)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp ON comments(timestamp)
        """)
        
        conn.commit()
        conn.close()
        print("[OK] Base de datos inicializada")
    
    def insert_comment(self, data: dict) -> int:
        """Insertar un nuevo comentario"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO comments 
            (linea, producto, edad, comentario, sentimiento, score, aspectos, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["linea"],
            data["producto"],
            data["edad"],
            data["comentario"],
            data["sentimiento"],
            data["score"],
            data["aspectos"],
            data["timestamp"]
        ))
        
        comment_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return comment_id
    
    def get_top_products(self, limit: int = 5) -> List[Tuple]:
        """Obtener productos más pedidos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT producto, COUNT(*) as cantidad
            FROM comments
            GROUP BY producto
            ORDER BY cantidad DESC
            LIMIT ?
        """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1]) for row in results]
    
    def get_least_products(self, limit: int = 5) -> List[Tuple]:
        """Obtener productos menos pedidos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT producto, COUNT(*) as cantidad
            FROM comments
            GROUP BY producto
            ORDER BY cantidad ASC
            LIMIT ?
        """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1]) for row in results]
    
    def get_sentiment_distribution(self) -> List[Tuple]:
        """Obtener distribución de sentimientos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT sentimiento, COUNT(*) as cantidad
            FROM comments
            GROUP BY sentimiento
            ORDER BY cantidad DESC
        """)
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1]) for row in results]
    
    def get_products_by_age(self) -> List[Tuple]:
        """Obtener productos preferidos por grupo de edad"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT edad, producto, COUNT(*) as cantidad
            FROM comments
            GROUP BY edad, producto
            ORDER BY edad, cantidad DESC
        """)
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1], row[2]) for row in results]
    
    def get_negative_comments(self, limit: int = 10) -> List[Tuple]:
        """Obtener comentarios negativos recientes"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, producto, comentario, score, timestamp
            FROM comments
            WHERE sentimiento = 'negativo'
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1], row[2], row[3], row[4]) for row in results]
    
    def get_trends(self, days: int = 7) -> List[Tuple]:
        """Obtener tendencias de los últimos N días"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Calcular fecha de inicio
        date_from = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor.execute("""
            SELECT 
                DATE(timestamp) as fecha,
                COUNT(*) as total_comentarios,
                AVG(CASE 
                    WHEN sentimiento = 'positivo' THEN 1.0
                    WHEN sentimiento = 'neutral' THEN 0.5
                    ELSE 0.0
                END) as sentimiento_promedio
            FROM comments
            WHERE timestamp >= ?
            GROUP BY DATE(timestamp)
            ORDER BY fecha
        """, (date_from,))
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1], row[2]) for row in results]
    
    def get_all_comments(self) -> List[Tuple]:
        """Obtener todos los comentarios (para wordcloud)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT comentario FROM comments")
        results = cursor.fetchall()
        conn.close()
        return [(row[0],) for row in results]
    
    def get_all_comments_detailed(self, limit: int = 100) -> List[Tuple]:
        """Obtener todos los comentarios con detalles completos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, linea, producto, edad, comentario, sentimiento, score, timestamp
            FROM comments
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        return [(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]) for row in results]
    
    def get_total_comments(self) -> int:
        """Obtener total de comentarios"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM comments")
        result = cursor.fetchone()
        conn.close()
        return result[0]
    
    def get_positive_percentage(self) -> float:
        """Obtener porcentaje de comentarios positivos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                CAST(SUM(CASE WHEN sentimiento = 'positivo' THEN 1 ELSE 0 END) AS FLOAT) / 
                COUNT(*) * 100 as porcentaje
            FROM comments
        """)
        
        result = cursor.fetchone()
        conn.close()
        return round(result[0], 2) if result[0] else 0.0
    
    def get_top_product(self) -> Tuple:
        """Obtener el producto más popular"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT producto, COUNT(*) as cantidad
            FROM comments
            GROUP BY producto
            ORDER BY cantidad DESC
            LIMIT 1
        """)
        
        result = cursor.fetchone()
        conn.close()
        return (result[0], result[1]) if result else (None, 0)
    
    def clear_all_comments(self):
        """Eliminar todos los comentarios (para testing)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM comments")
        conn.commit()
        conn.close()
        print("[!] Todos los comentarios han sido eliminados")
    
    def seed_sample_data(self):
        """Insertar datos de ejemplo para testing"""
        sample_comments = [
            # Comentarios de NIÑOS
            {
                "linea": "PostresAlCielo",
                "producto": "Fresas con Crema",
                "edad": "niño",
                "comentario": "¡Me encantó! Las fresas estaban súper dulces y la crema deliciosa. Es mi postre favorito.",
                "sentimiento": "positivo",
                "score": 0.96,
                "aspectos": '{"sabor": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "BebidasSabrositas",
                "producto": "Jugo Hit",
                "edad": "niño",
                "comentario": "El jugo estaba muy rico pero la botella es muy grande para mí.",
                "sentimiento": "neutral",
                "score": 0.68,
                "aspectos": '{"sabor": true, "tamaño": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Salchipapa",
                "edad": "niño",
                "comentario": "Las papas estaban crocantes y sabrosas. Me gustó mucho con salsa de tomate.",
                "sentimiento": "positivo",
                "score": 0.94,
                "aspectos": '{"sabor": true, "presentación": true}',
                "timestamp": datetime.now().isoformat()
            },
            
            # Comentarios de ADOLESCENTES
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Hamburguesa",
                "edad": "adolescente",
                "comentario": "La hamburguesa estaba deliciosa, jugosa y bien condimentada. El pan estaba fresco.",
                "sentimiento": "positivo",
                "score": 0.95,
                "aspectos": '{"sabor": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "PostresAlCielo",
                "producto": "Brownie con Helado",
                "edad": "adolescente",
                "comentario": "El brownie estaba rico pero el helado ya estaba derretido. El precio está bien.",
                "sentimiento": "neutral",
                "score": 0.65,
                "aspectos": '{"sabor": true, "temperatura": true, "precio": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "BebidasSabrositas",
                "producto": "Café",
                "edad": "adolescente",
                "comentario": "El café estaba frío y sin sabor. Muy decepcionante, esperaba mucho más.",
                "sentimiento": "negativo",
                "score": 0.88,
                "aspectos": '{"sabor": true, "temperatura": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Perro Caliente",
                "edad": "adolescente",
                "comentario": "Excelente perro caliente, las salsas muy buenas y el servicio rápido.",
                "sentimiento": "positivo",
                "score": 0.92,
                "aspectos": '{"sabor": true, "servicio": true}',
                "timestamp": datetime.now().isoformat()
            },
            
            # Comentarios de ADULTOS (18-50)
            {
                "linea": "PostresAlCielo",
                "producto": "Flan de Coco",
                "edad": "adulto",
                "comentario": "Me encantó el flan, textura perfecta y no muy dulce. Definitivamente volveré.",
                "sentimiento": "positivo",
                "score": 0.98,
                "aspectos": '{"sabor": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "BebidasSabrositas",
                "producto": "Limonada",
                "edad": "adulto",
                "comentario": "La limonada estaba demasiado dulce, exceso de azúcar. No me gustó para nada.",
                "sentimiento": "negativo",
                "score": 0.85,
                "aspectos": '{"sabor": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Arepa Rellena",
                "edad": "adulto",
                "comentario": "La arepa estaba deliciosa, bien rellena y el precio es justo. Recomendada.",
                "sentimiento": "positivo",
                "score": 0.93,
                "aspectos": '{"sabor": true, "precio": true, "tamaño": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "PostresAlCielo",
                "producto": "Cremoso de Limón",
                "edad": "adulto",
                "comentario": "Muy ácido para mi gusto, pero la presentación es bonita. Precio un poco elevado.",
                "sentimiento": "neutral",
                "score": 0.62,
                "aspectos": '{"sabor": true, "presentación": true, "precio": true}',
                "timestamp": datetime.now().isoformat()
            },
            
            # Comentarios de TERCERA EDAD (50+)
            {
                "linea": "BebidasSabrositas",
                "producto": "Agua",
                "edad": "tercera_edad",
                "comentario": "Agua fresca y limpia, justo lo que necesitaba. Precio accesible.",
                "sentimiento": "positivo",
                "score": 0.87,
                "aspectos": '{"calidad": true, "precio": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "PostresAlCielo",
                "producto": "Leche Asada",
                "edad": "tercera_edad",
                "comentario": "Excelente leche asada, suave y no muy dulce. Me recordó a la de mi abuela.",
                "sentimiento": "positivo",
                "score": 0.96,
                "aspectos": '{"sabor": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Empanada",
                "edad": "tercera_edad",
                "comentario": "La empanada estaba muy grasosa y pesada. No me cayó bien al estómago.",
                "sentimiento": "negativo",
                "score": 0.84,
                "aspectos": '{"calidad": true, "sabor": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "BebidasSabrositas",
                "producto": "Jugo de Mora",
                "edad": "tercera_edad",
                "comentario": "Jugo natural y delicioso, se nota la calidad de la fruta. Perfecto.",
                "sentimiento": "positivo",
                "score": 0.95,
                "aspectos": '{"sabor": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            
            # Más comentarios variados
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Hamburguesa",
                "edad": "adulto",
                "comentario": "La carne estaba seca y sin condimentos. El servicio fue lento, esperé 30 minutos.",
                "sentimiento": "negativo",
                "score": 0.91,
                "aspectos": '{"sabor": true, "servicio": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "BebidasSabrositas",
                "producto": "Café",
                "edad": "tercera_edad",
                "comentario": "Café recién hecho, caliente y aromático. Exactamente como me gusta.",
                "sentimiento": "positivo",
                "score": 0.94,
                "aspectos": '{"sabor": true, "temperatura": true, "calidad": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "PostresAlCielo",
                "producto": "Brownie con Helado",
                "edad": "niño",
                "comentario": "¡Súper rico! El brownie con chocolate y el helado de vainilla combinan perfecto.",
                "sentimiento": "positivo",
                "score": 0.97,
                "aspectos": '{"sabor": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "ComidaPaLaPancita",
                "producto": "Salchipapa",
                "edad": "adolescente",
                "comentario": "Demasiada sal en las papas. La salchicha estaba bien pero nada especial.",
                "sentimiento": "neutral",
                "score": 0.58,
                "aspectos": '{"sabor": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "BebidasSabrositas",
                "producto": "Limonada",
                "edad": "niño",
                "comentario": "La limonada está perfecta, no muy dulce ni muy ácida. Me gustó mucho.",
                "sentimiento": "positivo",
                "score": 0.92,
                "aspectos": '{"sabor": true}',
                "timestamp": datetime.now().isoformat()
            },
            {
                "linea": "PostresAlCielo",
                "producto": "Fresas con Crema",
                "edad": "adulto",
                "comentario": "Las fresas no estaban frescas, se notaban un poco viejas. Decepcionante.",
                "sentimiento": "negativo",
                "score": 0.86,
                "aspectos": '{"calidad": true, "sabor": true}',
                "timestamp": datetime.now().isoformat()
            }
        ]
        
        for comment in sample_comments:
            self.insert_comment(comment)
        
        print(f"[OK] Se insertaron {len(sample_comments)} comentarios de ejemplo (con 4 grupos de edad)")

# Test del módulo
if __name__ == "__main__":
    db = Database()
    print("Insertando datos de ejemplo...")
    db.seed_sample_data()
    
    print("\n=== ESTADÍSTICAS ===")
    print(f"Total comentarios: {db.get_total_comments()}")
    print(f"% Positivos: {db.get_positive_percentage()}%")
    print(f"\nTop 3 productos:")
    for prod, count in db.get_top_products(3):
        print(f"  - {prod}: {count}")
