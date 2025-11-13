# 🍔 SaborChat Backend - API de Análisis de Comentarios

Backend de FastAPI con análisis de sentimiento usando PySentimiento y Transformers.

## 🚀 Instalación Local

### 1. Crear entorno virtual

```bash
cd backend
python -m venv venv

# Activar en Linux/Mac:
source venv/bin/activate

# Activar en Windows:
venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

```bash
cp .env.example .env
# Edita .env y agrega tu token de Hugging Face (opcional)
```

Para obtener tu token de Hugging Face GRATIS:
1. Ve a https://huggingface.co/join
2. Crea una cuenta
3. Ve a https://huggingface.co/settings/tokens
4. Crea un nuevo token
5. Cópialo en el archivo `.env`

### 4. Iniciar servidor

```bash
python main.py
```

La API estará disponible en: http://localhost:8000

Documentación interactiva: http://localhost:8000/docs

## 📡 Endpoints Principales

### Productos
- `GET /api/products` - Obtener lista de productos

### Comentarios
- `POST /api/comments` - Crear nuevo comentario (analiza sentimiento automáticamente)
- `DELETE /api/comments/clear` - Borrar todos los comentarios

### Analytics
- `GET /api/analytics/top-products` - Top 5 productos más pedidos
- `GET /api/analytics/least-products` - Productos menos pedidos
- `GET /api/analytics/sentiment` - Distribución de sentimientos
- `GET /api/analytics/by-age` - Productos por grupo de edad
- `GET /api/analytics/negative-comments` - Comentarios negativos recientes
- `GET /api/analytics/trends?days=7` - Tendencias de los últimos N días
- `GET /api/analytics/wordcloud` - Palabras más mencionadas
- `GET /api/analytics/summary` - Resumen general

### WebSocket
- `WS /ws` - Actualizaciones en tiempo real

## 🧪 Probar la API

### Insertar datos de ejemplo

```bash
python database.py
```

### Probar análisis de sentimiento

```bash
python sentiment_analyzer.py
```

### Usando cURL

```bash
# Crear comentario
curl -X POST http://localhost:8000/api/comments \
  -H "Content-Type: application/json" \
  -d '{
    "linea": "ComidaPaLaPancita",
    "producto": "Hamburguesa",
    "edad": "adulto",
    "comentario": "La hamburguesa estaba deliciosa!"
  }'

# Ver productos más pedidos
curl http://localhost:8000/api/analytics/top-products

# Ver resumen
curl http://localhost:8000/api/analytics/summary
```

## 🐳 Desplegar en Railway (GRATIS)

1. Crea una cuenta en [railway.app](https://railway.app)
2. Conecta tu repositorio de GitHub
3. Railway detectará automáticamente que es un proyecto Python
4. Agrega las variables de entorno desde el panel de Railway
5. Agrega PostgreSQL:
   - Click en "New" > "Database" > "PostgreSQL"
   - Railway configurará automáticamente `DATABASE_URL`
6. Deploy automático

Tu API estará en: `https://tu-proyecto.railway.app`

## 🌐 Desplegar en Render (Alternativa GRATIS)

1. Crea una cuenta en [render.com](https://render.com)
2. New > Web Service
3. Conecta tu repositorio
4. Configuración:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Agrega variables de entorno
6. Agrega PostgreSQL (Plan Free)

## 📊 Modelos de NLP Usados

### PySentimiento (Principal)
- Modelo: `finiteautomata/beto-sentiment-analysis`
- Basado en BETO (BERT entrenado en español)
- Precisión: ~85% en sentimiento
- Clases: positivo, negativo, neutral

### Transformers
- Acceso a modelos de Hugging Face
- Tokenización avanzada
- Inference en CPU (rápido para producción)

## 🔧 Estructura del Backend

```
backend/
├── main.py                 # API principal con endpoints
├── sentiment_analyzer.py   # Análisis de sentimiento con PySentimiento
├── database.py            # Gestión de base de datos
├── requirements.txt       # Dependencias Python
├── .env.example          # Variables de entorno de ejemplo
├── saborchat.db          # Base de datos SQLite (generada automáticamente)
└── README.md             # Este archivo
```

## 🐛 Solución de Problemas

### Error: "No module named 'transformers'"
```bash
pip install transformers torch
```

### Error: "CUDA not available"
No hay problema, los modelos funcionan bien en CPU.

### Error: "Database locked"
```bash
# Reinicia el servidor
pkill -f uvicorn
python main.py
```

### Modelo tarda mucho en cargar
La primera vez que se carga el modelo, se descarga desde Hugging Face (~500MB).
Esto solo pasa una vez. Siguientes inicios son rápidos.

## 📈 Optimizaciones de Producción

1. **Cambiar a PostgreSQL**: Más robusto que SQLite
2. **Cachear modelos**: Los modelos se cargan una vez al iniciar
3. **Redis**: Para caché de resultados frecuentes
4. **Rate limiting**: Evitar abuse de la API
5. **Logging**: Monitoreo con Sentry o similar

## 📝 Notas

- El análisis de sentimiento funciona mejor con frases completas
- Los comentarios muy cortos (< 5 palabras) pueden dar resultados menos precisos
- El modelo está optimizado para español de Latinoamérica
- La base de datos SQLite es suficiente para ~10,000 comentarios
- Para más de 10,000 comentarios, usar PostgreSQL

## 🤝 Soporte

Si tienes problemas:
1. Revisa la documentación en `/docs`
2. Verifica los logs del servidor
3. Asegúrate de tener Python 3.8+
4. Verifica que todas las dependencias estén instaladas

¡Listo para conectar con el frontend React! 🚀
