# 🚀 Inicio Rápido - SaborChat Conversacional

## ✅ Problema Resuelto

Se actualizaron las siguientes librerías para compatibilidad con Windows:
- ✅ `sentence-transformers`: 2.2.2 → 5.1.2
- ✅ `transformers`: 4.35.2 → 4.57.1
- ✅ `torch`: 2.1.1 → 2.9.0
- ✅ Emojis reemplazados por texto ASCII compatible con Windows

## 📝 Pasos para Iniciar

### 1. Abrir Terminal en Backend

```bash
cd "C:\Users\Tuchis\Documents\Universidad\Noveno Semestre 2025-2\PLN\saborChat_v3\saborchat\backend"
```

### 2. Ejecutar el Servidor Conversacional

```bash
python main_conversational.py
```

**IMPORTANTE:** La primera vez tardará ~3-5 minutos porque descarga los modelos de HuggingFace:
- `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (~120 MB)
- `finiteautomata/beto-sentiment-analysis` (~420 MB)

Verás mensajes como:
```
[OK] Base de datos inicializada
Cargando modelo de sentimiento...
[OK] Modelo cargado exitosamente
[*] Cargando modelo de embeddings...
```

Cuando veas esto, el servidor está listo:
```
[*] Iniciando SaborChat API Conversacional...
[CHART] Documentación: http://localhost:8000/docs
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### 3. Abrir Frontend (Nueva Terminal)

```bash
cd "C:\Users\Tuchis\Documents\Universidad\Noveno Semestre 2025-2\PLN\saborChat_v3\saborchat\frontend"

# Reemplazar App.jsx con la versión conversacional
mv src\App.jsx src\App_old.jsx
mv src\App_new.jsx src\App.jsx

# Iniciar desarrollo
npm run dev
```

### 4. Abrir Navegador

- **Frontend:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs

---

## 🧪 Probar el Sistema

### Opción A: Desde el Frontend

1. Abre http://localhost:3000
2. Escribe: "hola"
3. Escribe: "mi nombre es Sami"
4. Escribe: "estuve en bedidassabrositas" (con errores a propósito)
5. Escribe: "tome un cafe"
6. Escribe: "tengo 25 años"
7. Escribe tu opinión del producto

### Opción B: Prueba el Módulo NLP Solo

```bash
cd backend
python conversational_nlp.py
```

Esto ejecutará pruebas automáticas de:
- Extracción de nombres
- Detección de productos con errores
- Similitud semántica
- Clasificación de edad

### Opción C: Probar API Directamente

```bash
# Analizar un mensaje
curl -X POST http://localhost:8000/api/conversation/analyze \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"Hola mi nombre es Sami\", \"context\": {}}"

# Calcular similitud
curl -X POST "http://localhost:8000/api/conversation/similarity?text1=hamburguesa&text2=burger"
```

---

## 🐛 Solución de Problemas

### Error: `ModuleNotFoundError: No module named 'unidecode'`

```bash
pip install unidecode
```

### Error: `Can't find model 'es_core_news_sm'`

```bash
python -m spacy download es_core_news_sm
```

### Error: Emojis / Unicode

Ya está resuelto. Si ves errores de encoding, todos los emojis fueron reemplazados con:
- ✅ → [OK]
- ⚠️ → [!]
- 🚀 → [*]

### Servidor no responde

**Causa:** Modelos todavía se están descargando.

**Solución:** Espera 3-5 minutos en la primera ejecución. Ve el progreso en la terminal.

### Puerto 8000 en uso

```bash
# Verificar qué está usando el puerto
netstat -ano | findstr :8000

# Matar el proceso (reemplaza PID con el número que viste)
taskkill /PID <PID> /F
```

---

## 📊 Verificar que Todo Funciona

### 1. Backend Funcionando

Abre: http://localhost:8000

Deberías ver:
```json
{
  "message": "SaborChat API Conversacional",
  "version": "2.0.0",
  "docs": "/docs",
  "features": ["NLP", "Embeddings", "Similitud Semántica", "Extracción de Entidades"]
}
```

### 2. Frontend Funcionando

Abre: http://localhost:3000

Deberías ver un chatbot con:
- Header morado/azul
- Badges: "Embeddings", "Similitud Semántica", "Tokenización"
- Campo de texto libre (no botones)

### 3. Análisis NLP Funcionando

En el chatbot, escribe: "hola mi nombre es Sami"

Deberías ver:
- Badge morado: "Intención: provide_name"
- Badge azul: "6 tokens"
- Badge verde: "Embedding: 384D"

---

## 🎓 Para Presentación

### Demostrar Tokenización

1. Escribe: "Mi nombre es Sami y probé el café"
2. Muestra el badge de "X tokens procesados"
3. Explica que cada palabra es un token

### Demostrar Embeddings

1. En la documentación API (http://localhost:8000/docs)
2. Prueba el endpoint `/api/conversation/analyze`
3. Muestra el campo `embedding.dimension: 384`

### Demostrar Similitud Semántica

1. Ve a http://localhost:8000/docs
2. Prueba `/api/conversation/similarity`
3. Compara:
   - "cafe" vs "Café" → alta similitud (~0.92)
   - "hamburguesa" vs "burger" → alta similitud (~0.75)
   - "cafe" vs "hamburguesa" → baja similitud (~0.30)

### Demostrar Extracción de Entidades

En el chatbot:
1. "Mi nombre es Sami" → extrae "Sami"
2. "bedidassabrositas" → detecta "BebidasSabrositas"
3. "tengo 25 años" → clasifica como "adulto"

### Demostrar Normalización

Explica que el sistema:
- Quita tildes: "café" → "cafe"
- Convierte a minúsculas: "CAFÉ" → "cafe"
- Permite comparaciones fáciles

---

## ⚡ Comandos Rápidos

```bash
# Iniciar todo (2 terminales)

# Terminal 1: Backend
cd backend
python main_conversational.py

# Terminal 2: Frontend
cd frontend
npm run dev
```

---

## 📱 Acceso desde Celular

Si quieres probar desde tu celular en la misma red:

1. Obtén tu IP local:
   ```bash
   ipconfig
   # Busca "Dirección IPv4" (ej: 192.168.1.100)
   ```

2. En el celular abre:
   ```
   http://TU_IP:3000
   ```

---

## 🎯 Siguiente Paso

Una vez que veas el servidor corriendo (mensaje "Uvicorn running"), abre:

**Frontend:** http://localhost:3000

Y empieza a conversar con el bot de forma natural!

---

## 💡 Tips

- El primer mensaje tarda más (carga modelos)
- Escribe con errores para probar fuzzy matching
- Observa los badges de NLP en cada respuesta
- Revisa el "Contexto de conversación" que se muestra abajo

¡Disfruta tu chatbot con PLN avanzado! 🎉
