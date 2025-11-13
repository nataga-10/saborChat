# 🚀 Guía de Despliegue de SaborChat - Paso a Paso

Esta guía te llevará desde cero hasta tener SaborChat funcionando en la nube, **100% GRATIS**.

---

## 📋 Requisitos Previos

- [ ] Cuenta de GitHub (gratis)
- [ ] Cuenta de Hugging Face (gratis) - Opcional pero recomendado
- [ ] Node.js instalado en tu computadora
- [ ] Python 3.8+ instalado en tu computadora
- [ ] Git instalado

---

## PARTE 1: Preparar el Código

### 1.1 Subir a GitHub

```bash
# En la carpeta saborchat/
git init
git add .
git commit -m "Initial commit - SaborChat"

# Crea un repositorio en github.com y luego:
git remote add origin https://github.com/TU-USUARIO/saborchat.git
git push -u origin main
```

### 1.2 Obtener Token de Hugging Face (OPCIONAL)

1. Ve a: https://huggingface.co/join
2. Crea una cuenta gratis
3. Ve a: https://huggingface.co/settings/tokens
4. Click en "New token"
5. Nombre: "SaborChat"
6. Tipo: "Read"
7. Copia el token (lo usaremos después)

---

## PARTE 2: Desplegar el Backend en Railway

### 2.1 Crear Cuenta en Railway

1. Ve a: https://railway.app
2. Click en "Login" → "Login with GitHub"
3. Autoriza Railway a acceder a tus repositorios

### 2.2 Crear Nuevo Proyecto

1. Click en "New Project"
2. Selecciona "Deploy from GitHub repo"
3. Busca y selecciona tu repositorio "saborchat"
4. Railway detectará automáticamente que es Python

### 2.3 Configurar el Proyecto

1. En "Settings" → "Root Directory":
   - Cambia a: `backend`

2. En "Variables":
   - Click en "New Variable"
   - Agrega:
     - `HUGGINGFACE_TOKEN` = tu_token_de_hugging_face (el que copiaste antes)
     - `PORT` = 8000

### 2.4 Agregar Base de Datos PostgreSQL

1. En tu proyecto, click en "New"
2. Selecciona "Database" → "Add PostgreSQL"
3. Railway automáticamente:
   - Crea la base de datos
   - Configura `DATABASE_URL` (no necesitas hacer nada)

### 2.5 Deploy

1. Railway comenzará el deploy automáticamente
2. Espera ~5 minutos (primera vez es más lento porque descarga el modelo)
3. Verás "Deployment successful" ✅

### 2.6 Obtener la URL del Backend

1. En tu servicio de backend, click en "Settings"
2. En "Domains" → "Generate Domain"
3. Railway te dará una URL como: `saborchat-production.up.railway.app`
4. **COPIA ESTA URL** (la necesitarás para el frontend)

### 2.7 Probar el Backend

Abre en tu navegador:
```
https://tu-backend.railway.app/docs
```

Deberías ver la documentación de la API de FastAPI 🎉

---

## PARTE 3: Desplegar el Frontend en Vercel

### 3.1 Crear Cuenta en Vercel

1. Ve a: https://vercel.com
2. Click en "Sign Up"
3. Selecciona "Hobby" (gratis)
4. Conecta con GitHub

### 3.2 Importar Proyecto

1. Click en "Add New..." → "Project"
2. Busca tu repositorio "saborchat"
3. Click en "Import"

### 3.3 Configurar el Proyecto

1. **Root Directory**: Cambia a `frontend`

2. **Build Settings**:
   - Framework Preset: Vite
   - Build Command: `npm run build`
   - Output Directory: `dist`

3. **Environment Variables**:
   - Click en "Add"
   - Name: `VITE_API_URL`
   - Value: `https://tu-backend.railway.app` (la URL que copiaste antes)
   - **IMPORTANTE**: No agregues `/` al final

### 3.4 Deploy

1. Click en "Deploy"
2. Espera ~2 minutos
3. Verás "Deployment successful" ✅

### 3.5 Obtener la URL del Frontend

Vercel te dará una URL como:
```
https://saborchat.vercel.app
```

---

## PARTE 4: Configurar CORS en el Backend

**IMPORTANTE**: Para que el frontend pueda comunicarse con el backend.

### 4.1 En Railway

1. Ve a tu proyecto de backend en Railway
2. Click en "Variables"
3. Agrega:
   - `ALLOWED_ORIGINS` = `https://tu-frontend.vercel.app`

### 4.2 Redeploy

Railway hará redeploy automáticamente cuando cambies las variables.

---

## PARTE 5: Insertar Datos de Ejemplo

Para demostrar el sistema con datos, tienes 2 opciones:

### Opción A: Desde tu computadora

```bash
# Conecta a tu base de datos en Railway
# Obtén DATABASE_URL de Railway → Variables

cd backend
python database.py
```

### Opción B: Usar la API directamente

1. Ve a: `https://tu-backend.railway.app/docs`
2. Usa el endpoint `POST /api/comments`
3. Envía varios comentarios de prueba

---

## PARTE 6: Probar Todo el Sistema

### 6.1 Probar el Chatbot

1. Abre: `https://tu-frontend.vercel.app`
2. Debería cargarse el chatbot
3. Completa el flujo: elige línea → producto → edad → comenta
4. Deberías recibir confirmación

### 6.2 Probar el Dashboard

1. Abre: `https://tu-frontend.vercel.app/dashboard`
2. Deberías ver las gráficas con los datos
3. Prueba actualizar (botón "Actualizar")

### 6.3 Probar desde Celular

1. Abre las mismas URLs en el celular
2. Todo debería funcionar perfectamente

---

## ✅ Checklist Final

- [ ] Backend desplegado en Railway
- [ ] PostgreSQL configurado
- [ ] Frontend desplegado en Vercel
- [ ] CORS configurado correctamente
- [ ] Datos de ejemplo insertados
- [ ] Chatbot funciona
- [ ] Dashboard funciona
- [ ] Funciona en celular

---

## 🎯 URLs Finales

Anota tus URLs aquí:

```
Backend (API): https://___________________________.railway.app
Frontend (Web): https://___________________________.vercel.app
Dashboard: https://___________________________.vercel.app/dashboard
API Docs: https://___________________________.railway.app/docs
```

---

## 🐛 Problemas Comunes

### "Failed to fetch" en el frontend

**Causa**: CORS mal configurado  
**Solución**: Verifica que `ALLOWED_ORIGINS` en Railway incluya tu URL de Vercel

### Las gráficas no muestran datos

**Causa**: No hay datos en la base de datos  
**Solución**: Inserta datos de ejemplo (Parte 5)

### El backend tarda mucho en cargar

**Causa**: Primera carga descarga el modelo de Hugging Face  
**Solución**: Es normal, espera 5-10 minutos. Siguientes cargas son rápidas.

### Error 502 en Railway

**Causa**: El backend está iniciando  
**Solución**: Espera 2-3 minutos y recarga

---

## 💡 Consejos Pro

1. **Dominio Personalizado** (Opcional):
   - En Vercel: Settings → Domains → Add
   - Puedes usar un dominio gratis de Freenom

2. **Monitoreo**:
   - Railway y Vercel tienen dashboards de logs
   - Revisa si hay errores

3. **Actualizaciones**:
   - Haz push a GitHub
   - Railway y Vercel redeploy automáticamente

4. **Backup de DB**:
   - Railway: Settings → Backup
   - Configura backups automáticos

---

## 🎓 Para la Presentación

### Preparación (1 día antes)

1. Inserta ~20 comentarios variados (positivos, negativos, neutrales)
2. Prueba que todo funciona
3. Ten las URLs anotadas
4. Prepara tu celular y el del profesor

### Durante la Presentación

1. Muestra el chatbot en TU celular
2. Deja un comentario en vivo
3. Muestra el dashboard en el celular del PROFESOR
4. Explica las gráficas
5. Muestra cómo se actualiza en tiempo real
6. Explica la tecnología PLN

### Pitch de Venta (2 minutos)

> "Este es SaborChat, un sistema que convierte opiniones en decisiones. Usé PySentimiento, un modelo de transformers entrenado en español, para analizar automáticamente el sentimiento de cada comentario. El sistema detecta si los clientes están felices o hay problemas, identifica qué productos son más populares por edad, y genera alertas de comentarios negativos. Todo esto desplegado en la nube gratis usando Railway para el backend con FastAPI y Vercel para el frontend en React. Los restaurantes pueden acceder desde cualquier dispositivo, y los clientes tienen una forma rápida y natural de dar feedback. Es 100% funcional, escalable y listo para vender."

---

## 🎉 ¡Listo!

Tu sistema está desplegado y funcionando en producción.  
**Comparte las URLs con tu profesor y demuestra el poder de SaborChat** 🚀

---

## 📞 Soporte

Si tienes problemas durante el despliegue:

1. Revisa los logs en Railway y Vercel
2. Verifica cada paso de esta guía
3. Busca el error específico en Google
4. Revisa los README de backend/ y frontend/

**¡Mucha suerte con tu presentación!** 🍀
