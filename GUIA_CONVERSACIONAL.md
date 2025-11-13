# 🤖 Guía de SaborChat Conversacional - PLN Avanzado

## 📚 Descripción

Esta versión mejorada de SaborChat utiliza técnicas avanzadas de Procesamiento de Lenguaje Natural (PLN) para permitir una conversación natural con el usuario, detectando automáticamente:
- Saludos
- Nombres de personas
- Líneas de productos (con errores de escritura)
- Productos específicos
- Edad del usuario
- Sentimientos en los comentarios

## 🧠 Técnicas de PLN Implementadas

### 1. **Tokenización**
- Divide el texto en palabras (tokens)
- Análisis con spaCy para Part-of-Speech tagging
- Lematización de palabras

**Ejemplo:**
```
Entrada: "Hola! Mi nombre es Sami"
Tokens: ["Hola", "!", "Mi", "nombre", "es", "Sami"]
Número de tokens: 6
```

### 2. **Embeddings (Representación Vectorial)**
- Modelo: `paraphrase-multilingual-MiniLM-L12-v2`
- Convierte texto en vectores de 384 dimensiones
- Captura el significado semántico del texto

**Ejemplo:**
```
Entrada: "café delicioso"
Embedding: [0.12, -0.45, 0.78, ..., 0.34] (384 dimensiones)
Norma: 8.523
```

### 3. **Similitud Semántica**
- Compara el significado de dos textos usando similitud coseno
- Permite matching difuso (fuzzy matching)
- Tolerante a errores de escritura

**Ejemplo:**
```
Usuario escribe: "bedidassabrositas"
Sistema detecta: "BebidasSabrositas" (similitud: 0.89)

Usuario escribe: "tomé un cafe"
Sistema detecta: "Café" (similitud: 0.92)
```

### 4. **Extracción de Entidades (NER)**
- **Nombres de personas:** "Mi nombre es Sami" → extrae "Sami"
- **Edad:** "tengo 25 años" → clasifica como "adulto"
- **Productos:** "la hamburguesa" → detecta "Hamburguesa"
- **Líneas de productos:** "estuve en BebidasSabrositas"

### 5. **Normalización de Texto**
- Elimina tildes: "café" → "cafe"
- Convierte a minúsculas
- Elimina espacios extras
- Facilita comparaciones

### 6. **Detección de Intenciones**
- `greeting`: Saludo inicial
- `provide_name`: Dar nombre
- `mention_product_line`: Mencionar línea de productos
- `mention_product`: Mencionar producto específico
- `provide_age`: Dar edad
- `general_comment`: Comentario general

### 7. **Análisis de Sentimiento (BETO)**
- Modelo BERT entrenado en español
- Clasifica: Positivo, Negativo, Neutral
- Proporciona confianza del resultado

---

## 🎯 Flujo de Conversación

### Paso 1: Saludo
**Usuario puede escribir:**
- "Hola"
- "Buenos días"
- "Buenas tardes"
- "Hey"
- "Qué tal"

**El bot detecta:** Intención `greeting`

**Bot responde:**
```
¡Hola! 👋 Me encantaría conocerte mejor. ¿Cuál es tu nombre?
```

### Paso 2: Nombre
**Usuario puede escribir:**
- "Mi nombre es Sami"
- "Soy Juan"
- "Me llamo María"
- "Pedro" (solo el nombre)

**El bot extrae:** Nombre usando regex y NER

**Bot responde:**
```
¡Encantado de conocerte, Sami! 🌟
Ahora cuéntame, ¿en cuál de nuestras líneas de productos estuviste?
Tenemos BebidasSabrositas, ComidaPaLaPancita o PostresAlCielo.
```

### Paso 3: Línea de Productos
**Usuario puede escribir (con errores):**
- "estuve en bedidassabrositas"
- "fui a comida pa la pancita"
- "probé algo de postres al cielo"
- "BebidasSabrositas"

**El bot usa:** Similitud semántica + Fuzzy matching

**Bot responde:**
```
¡Perfecto! Detecté que estuviste en BebidasSabrositas (confianza: 89.3%).
¿Qué producto específico probaste?
```

### Paso 4: Producto Específico
**Usuario puede escribir:**
- "tomé un cafe"
- "la limonada"
- "probé el jugo de mora"
- "hamburguesa"

**El bot usa:** Embeddings + Similitud semántica

**Bot responde:**
```
¡Genial! Café es una excelente elección (confianza: 92.1%).
Para entender mejor tus preferencias, ¿podrías decirme tu edad aproximada?
```

### Paso 5: Edad
**Usuario puede escribir:**
- "tengo 25 años"
- "soy adulto"
- "15 años"
- "soy de la tercera edad"

**El bot detecta:** Grupo de edad

**Bot responde:**
```
Perfecto, grupo de edad: Adulto/a.
Ahora cuéntame, ¿qué te pareció el producto?
Puedes hablar sobre el sabor, el precio, el tamaño, o lo que quieras 😊
```

### Paso 6: Comentario Final
**Usuario escribe su opinión:**
```
"El café estaba delicioso, muy rico el sabor y a buen precio.
Me encantó la presentación también."
```

**El bot analiza:**
- **Sentimiento:** Positivo (95.2%)
- **Aspectos mencionados:** sabor, precio, presentación
- **Tokenización:** 15 tokens
- **Palabras positivas:** delicioso, rico, encantó

**Bot responde:**
```
🎯 ¡Análisis completado con éxito!

😊 Sentimiento detectado: POSITIVO
📊 Confianza: 95.2%

🔤 Tokenización: 15 tokens procesados
🧠 Embedding: Vectores de 768 dimensiones

✅ Palabras positivas: delicioso, rico, encantó

¡Tu feedback es muy valioso para nosotros! Gracias por compartirlo, Sami.
```

---

## 🚀 Cómo Iniciar el Sistema

### Backend (API Conversacional)

1. **Instalar dependencias:**
```bash
cd backend
pip install -r requirements_conversational.txt
```

2. **Descargar modelo de spaCy (opcional):**
```bash
python -m spacy download es_core_news_sm
```

3. **Iniciar servidor conversacional:**
```bash
python main_conversational.py
```

El servidor se iniciará en: `http://localhost:8000`

### Frontend (Chatbot Conversacional)

1. **Reemplazar App.jsx:**
```bash
cd frontend/src
mv App.jsx App_old.jsx
mv App_new.jsx App.jsx
```

2. **Iniciar desarrollo:**
```bash
cd frontend
npm run dev
```

El chatbot estará en: `http://localhost:3000`

---

## 🔍 Probando las Técnicas de PLN

### Prueba 1: Similitud Semántica

**Endpoint:** `POST /api/conversation/similarity`

```bash
curl -X POST http://localhost:8000/api/conversation/similarity \
  -d "text1=hamburguesa deliciosa" \
  -d "text2=Hamburguesa"
```

**Respuesta:**
```json
{
  "text1": "hamburguesa deliciosa",
  "text2": "Hamburguesa",
  "similarity": 0.8234,
  "percentage": "82.3%",
  "interpretation": "alta"
}
```

### Prueba 2: Análisis Conversacional

**Endpoint:** `POST /api/conversation/analyze`

```bash
curl -X POST http://localhost:8000/api/conversation/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hola! Mi nombre es Sami",
    "context": {}
  }'
```

**Respuesta:**
```json
{
  "success": true,
  "user_message": "Hola! Mi nombre es Sami",
  "bot_response": "¡Encantado de conocerte, Sami! ...",
  "nlp_analysis": {
    "intent": "provide_name",
    "confidence": 0.9,
    "entities": {
      "name": "Sami"
    },
    "normalized_text": "hola mi nombre es sami"
  },
  "tokenization": {
    "tokens": ["Hola", "!", "Mi", "nombre", "es", "Sami"],
    "num_tokens": 6,
    "normalized": "hola mi nombre es sami"
  },
  "embedding": {
    "dimension": 384,
    "norm": 7.234
  }
}
```

---

## 📊 Ejemplos de Conversaciones Completas

### Ejemplo 1: Conversación Exitosa

```
Usuario: hola
Bot: ¡Hola! 👋 Me encantaría conocerte mejor. ¿Cuál es tu nombre?

Usuario: mi nombre es Sami
Bot: ¡Encantado de conocerte, Sami! 🌟 Ahora cuéntame, ¿en cuál de nuestras líneas...

Usuario: estuve en bedidassabrositas
Bot: ¡Perfecto! Detecté que estuviste en BebidasSabrositas (confianza: 89.3%)...

Usuario: tomé un cafe
Bot: ¡Genial! Café es una excelente elección (confianza: 92.1%)...

Usuario: tengo 25 años
Bot: Perfecto, grupo de edad: Adulto/a. Ahora cuéntame, ¿qué te pareció...

Usuario: el café estaba delicioso, muy rico el sabor
Bot: 🎯 ¡Análisis completado con éxito!
     😊 Sentimiento detectado: POSITIVO
     📊 Confianza: 95.2%
     ...
```

### Ejemplo 2: Con Errores de Escritura

```
Usuario: buenas
Bot: ¡Hola! 👋 Me encantaría conocerte mejor...

Usuario: soy maria
Bot: ¡Encantado de conocerte, Maria! 🌟...

Usuario: probe algo de ComidaPaLaPancita
Bot: ¡Perfecto! Detecté que estuviste en ComidaPaLaPancita...

Usuario: hamburgesa  [Error de escritura]
Bot: ¡Genial! Hamburguesa es una excelente elección (confianza: 88.7%)...

Usuario: 16
Bot: Perfecto, grupo de edad: Adolescente...

Usuario: estaba muy rica pero un poco cara
Bot: 🎯 ¡Análisis completado con éxito!
     😐 Sentimiento detectado: NEUTRAL
     📊 Confianza: 67.3%
     ✅ Palabras positivas: rica
     ⚠️ Palabras negativas: cara
```

---

## 🎓 Para Presentación Académica

### Puntos a Destacar

1. **Tokenización:**
   - Muestra cómo se divide "Mi nombre es Sami" en tokens
   - Explica el conteo de tokens

2. **Embeddings:**
   - Vectores de 384 dimensiones
   - Captura significado semántico
   - Permite comparaciones matemáticas

3. **Similitud Semántica:**
   - Demuestra con "cafe" vs "Café" (alta similitud)
   - Tolerancia a errores: "bedidassabrositas" → "BebidasSabrositas"

4. **Extracción de Entidades:**
   - Nombres: regex + spaCy NER
   - Productos: embeddings pre-calculados
   - Edad: patrones + números

5. **Normalización:**
   - Quitar tildes: útil para comparaciones
   - Minúsculas: "CAFÉ" = "café" = "Café"

6. **Análisis de Sentimiento:**
   - Modelo BETO (BERT español)
   - 768 dimensiones
   - Confianza cuantificable

---

## 🔧 Configuración Avanzada

### Ajustar Umbrales de Similitud

En `conversational_nlp.py`:

```python
# Línea de productos (más estricto)
def find_best_product_line(self, text: str, threshold: float = 0.5):
    ...

# Productos (más tolerante)
def find_best_product(self, text: str, threshold: float = 0.4):
    ...
```

**Threshold más alto (0.7):** Más preciso, menos tolerante a errores
**Threshold más bajo (0.3):** Más tolerante, puede tener falsos positivos

### Agregar Más Productos

En `main_conversational.py`:

```python
products = {
    "BebidasSabrositas": [
        "Limonada",
        "Café",
        # Agregar aquí
        "Té Helado",
        "Smoothie"
    ],
    ...
}
```

**Importante:** Reiniciar el servidor para recalcular embeddings.

---

## 🐛 Troubleshooting

### Error: `ModuleNotFoundError: No module named 'unidecode'`
**Solución:**
```bash
pip install unidecode
```

### Error: `Can't find model 'es_core_news_sm'`
**Solución:**
```bash
python -m spacy download es_core_news_sm
```

### Advertencia: `Model was not found in cache`
**Solución:** Primera vez descarga modelos de HuggingFace, esperar unos minutos.

### El bot no detecta mi producto
**Posibles causas:**
- Similitud muy baja (threshold no alcanzado)
- Producto no está en el catálogo
- Nombre muy diferente

**Solución:** Reducir threshold o agregar sinónimos.

---

## 📈 Métricas de Performance

- **Tokenización:** ~1ms
- **Embedding:** ~50ms (primera vez), ~10ms (siguientes)
- **Similitud:** ~5ms
- **Análisis completo:** ~100-150ms

**Optimización:** Los embeddings de productos se pre-calculan al iniciar.

---

## 🎯 Conclusión

Este chatbot demuestra técnicas avanzadas de PLN:

✅ **Tokenización** - División inteligente de texto
✅ **Embeddings** - Representación vectorial semántica
✅ **Similitud** - Comparación matemática de significados
✅ **NER** - Extracción de entidades nombradas
✅ **Normalización** - Tolerancia a variaciones
✅ **Sentimiento** - Clasificación automática con BERT

Ideal para presentar en clase de PLN, demostrando comprensión práctica de conceptos teóricos.

---

**¿Preguntas?** Revisa la documentación de la API en: `http://localhost:8000/docs`
