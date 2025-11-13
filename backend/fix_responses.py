"""
Mejorar las respuestas del bot para mostrar correcciones de forma impresionante
"""

with open('main_conversational.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Buscar y reemplazar la función generate_bot_response
old_function_start = 'def generate_bot_response(analysis: Dict, context: Dict) -> str:'
old_function_end = '    else:\n        return "¿En qué puedo ayudarte? [?]"'

# Buscar la función completa
import re
match = re.search(
    r'(def generate_bot_response\(analysis: Dict, context: Dict\) -> str:.*?)(\ndef [a-z_]+|\Z)',
    content,
    re.DOTALL
)

if match:
    old_function = match.group(1)

    new_function = '''def generate_bot_response(analysis: Dict, context: Dict) -> str:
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
                return f"[>>] **¡WOW!** Escribiste '**{user_wrote}**' y detecté **{detected}** (confianza: **{round(confidence*100, 1)}%**)\\n\\n[ABC] Corrección automática aplicada gracias a PLN\\n[BRAIN] Similitud semántica: {round(line_info.get('similarity_score', 0)*100, 1)}%\\n\\n¿Qué producto específico probaste?"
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
                return f"[>>] **¡Increíble!** Escribiste '**{user_wrote}**' y detecté **{product}** (confianza: **{round(confidence*100, 1)}%**)\\n\\n[ABC] Corrección automática por PLN\\n[BRAIN] Similitud: {round(product_info.get('similarity_semantic', 0)*100, 1)}% semántica, {round(product_info.get('similarity_fuzzy', 0)*100, 1)}% fuzzy\\n\\nPara entender mejor tus preferencias, ¿podrías decirme tu edad aproximada?"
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
        return "¿En qué puedo ayudarte? [?]"'''

    content = content.replace(old_function, new_function)

    with open('main_conversational.py', 'w', encoding='utf-8') as f:
        f.write(content)

    print("[OK] Respuestas del bot mejoradas!")
    print("")
    print("Ahora muestra EXPLICITAMENTE:")
    print("  - Lo que escribiste vs lo detectado")
    print("  - Correcciones automaticas visibles")
    print("  - Porcentajes de similitud semantica y fuzzy")
    print("  - Mensajes WOW e Increible")
    print("")
    print("Ejemplo:")
    print("  Usuario: 'bedidassabrositas'")
    print("  Bot: '¡WOW! Escribiste bedidassabrositas y detecte BebidasSabrositas'")
    print("       'Correccion automatica aplicada gracias a PLN'")
    print("       'Similitud semantica: 85%'")
    print("")
    print("Reinicia: python main_conversational.py")
else:
    print("[ERROR] No se pudo encontrar la funcion")
