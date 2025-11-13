# 📱 Guía para Acceder desde tu Celular

¡Perfecto! Ahora puedes acceder a SaborChat desde tu celular y que tu profesor lo vea también.

---

## 🌐 PASO 1: Encontrar tu IP Local

### En Windows (PowerShell o CMD):

```powershell
ipconfig
```

**Busca la línea que dice "Dirección IPv4"**. Se verá algo así:
```
Dirección IPv4. . . . . . . . . . . : 192.168.1.15
```

**Anota ese número** (en este ejemplo: `192.168.1.15`)

### En Mac:

```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

### En Linux:

```bash
hostname -I
```

---

## 🔧 PASO 2: Configurar Vite para Acceso Externo

### Opción A: Modificar vite.config.js (RECOMENDADO)

Edita el archivo `frontend/vite.config.js` y cámbialo a:

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',  // ← Permite acceso desde otros dispositivos
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

**Guarda el archivo** y **reinicia** el frontend:
```powershell
# Presiona Ctrl+C para detener
# Luego vuelve a iniciar:
npm run dev
```

### Opción B: Comando directo (sin modificar archivo)

```powershell
npm run dev -- --host 0.0.0.0
```

---

## 📱 PASO 3: Acceder desde el Celular

1. **Asegúrate de que tu celular esté en la misma WiFi** que tu computadora

2. **Abre el navegador** en tu celular (Chrome, Safari, etc.)

3. **Escribe la URL** usando tu IP:
   ```
   http://TU-IP:3000
   ```
   
   **Ejemplo**: Si tu IP es `192.168.1.15`:
   ```
   http://192.168.1.15:3000
   ```

4. **¡Deberías ver el chatbot!** 🎉

---

## 🔑 PASO 4: Acceder al Dashboard

Para acceder al dashboard desde el celular:

1. **En el navegador del celular**, ve a:
   ```
   http://TU-IP:3000/dashboard
   ```
   O simplemente:
   ```
   http://TU-IP:3000/login
   ```

2. **Ingresa las credenciales**:
   - **Usuario**: `admin`
   - **Contraseña**: `saborchat12345`

3. **¡Listo!** Ahora puedes ver el dashboard desde el celular 📊

---

## 🎓 Para la Presentación con tu Profesor

### Escenario Ideal:

1. **Tu laptop**:
   - Backend corriendo en puerto 8000
   - Frontend corriendo en puerto 3000 (con `--host 0.0.0.0`)
   
2. **Tu celular**:
   - Abre `http://TU-IP:3000`
   - Usa el chatbot para dejar comentarios
   
3. **Celular del profesor**:
   - Dale la URL: `http://TU-IP:3000/login`
   - Credenciales: `admin` / `saborchat12345`
   - Verá el dashboard actualizándose en tiempo real mientras dejas comentarios

**¡Efecto WOW!** 🤯

---

## 🐛 Solución de Problemas

### ❌ No puedo acceder desde el celular

**Causa**: Firewall de Windows bloqueando conexiones

**Solución**:
1. Abre el **Panel de Control**
2. Ve a **Sistema y Seguridad** > **Firewall de Windows Defender**
3. Click en **Permitir una aplicación a través del Firewall**
4. Busca **Node.js** y marca las casillas de "Privada" y "Pública"
5. Click en **Aceptar**

### ❌ Dice "No se puede acceder a este sitio"

**Solución**:
1. Verifica que tu celular esté en la **misma red WiFi**
2. Verifica que escribiste bien la IP (sin espacios)
3. Asegúrate de que el frontend esté corriendo con `--host 0.0.0.0`
4. Prueba accediendo desde tu computadora primero: `http://TU-IP:3000`

### ❌ Funciona en la computadora pero no en el celular

**Solución**:
```powershell
# Detén el frontend (Ctrl+C)
# Reinicia con:
npm run dev -- --host 0.0.0.0
```

### ❌ Error de CORS en el celular

**Solución**: El backend ya está configurado para aceptar conexiones de cualquier origen. Si aún así tienes problemas, edita `backend/main.py` y cambia:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Ya está así por defecto
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 💡 Tips para la Presentación

1. **Prueba antes**: Verifica que funciona 30 minutos antes de la presentación

2. **Anota tu IP**: Ten escrita tu IP en un papel para darle al profesor

3. **WiFi estable**: Usa WiFi de la universidad, no datos móviles

4. **Batería**: Asegúrate de que tu laptop tenga carga suficiente

5. **Plan B**: Si el celular falla, muestra todo desde tu laptop

---

## 🎬 Flujo de Demo con Celular

```
1. PREPARACIÓN (antes de la clase):
   - Backend corriendo
   - Frontend corriendo con --host 0.0.0.0
   - Verifica acceso desde tu celular
   - Inserta 10-15 comentarios de ejemplo

2. INICIO DE PRESENTACIÓN:
   - Muestra el chatbot en TU celular
   - Deja un comentario en vivo
   
3. MOMENTO WOW:
   - Dale tu IP al profesor: "Ingresa a http://192.168.X.X:3000/login"
   - Credenciales: admin / saborchat12345
   - Mientras él ve el dashboard en su celular...
   - Tú dejas más comentarios desde tu celular
   - ¡Las gráficas se actualizan en vivo! 🤯

4. EXPLICACIÓN TÉCNICA:
   - "Estoy usando FastAPI en el backend con análisis de PLN..."
   - "El frontend es React con actualizaciones en tiempo real..."
   - "El modelo BETO analiza sentimientos en español..."
```

---

## 📊 Verificación Final

Antes de la presentación, verifica:

- [ ] Backend corriendo (http://localhost:8000/docs funciona)
- [ ] Frontend corriendo con --host 0.0.0.0
- [ ] Puedes acceder desde tu celular
- [ ] El login funciona (admin / saborchat12345)
- [ ] El dashboard muestra datos
- [ ] Hay comentarios de ejemplo (10-15)
- [ ] Tu IP está anotada
- [ ] Ambos celulares están en la misma WiFi

---

¡Ahora sí estás listo para impresionar! 🚀📱✨
