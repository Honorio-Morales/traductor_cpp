import streamlit as st
import time
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# 1. Estructura Estricta (Con reglas de formato para que no se vea en una línea)
class SchemaTraductorHABA(BaseModel):
    codigo_scala: str = Field(description="El código fuente traducido a Scala funcional, formateado OBLIGATORIAMENTE con saltos de línea (\\n) y sangrías correctas.")
    analisis_cambios: str = Field(description="Explicación breve de los cambios realizados.")
    tasa_componibilidad_estimada: int = Field(description="Porcentaje de éxito.")

# 2. Configuración Base de la Página
st.set_page_config(layout="wide", page_title="Transpilador HABA", initial_sidebar_state="expanded")

# 3. Inyección Agresiva de CSS y Google Material Icons
st.markdown("""
    <link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
    <style>
        #MainMenu {visibility: hidden;}
        header {visibility: hidden;}
        footer {visibility: hidden;}
        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', Roboto, sans-serif;
            background-color: #F8FAFC;
        }
        .header-box { padding: 1.5rem 0; border-bottom: 1px solid #E2E8F0; margin-bottom: 2rem; }
        .main-title { display: flex; align-items: center; gap: 12px; font-size: 2.2rem; font-weight: 800; color: #0F172A; margin: 0; }
        .sub-title { color: #64748B; font-size: 1.1rem; margin-top: 8px; margin-left: 45px; }
        .section-title { display: flex; align-items: center; gap: 8px; color: #334155; font-size: 1.1rem; font-weight: 600; margin-bottom: 10px; }
        .stButton > button { background-color: #2563EB !important; color: white !important; font-weight: 600 !important; border-radius: 6px !important; border: none !important; padding: 0.6rem !important; transition: all 0.3s ease !important; box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.2) !important; }
        .stButton > button:hover { background-color: #1D4ED8 !important; box-shadow: 0 10px 15px -3px rgba(37, 99, 235, 0.3) !important; }
        .feedback-card { background-color: #FFFFFF; border-radius: 8px; padding: 1.5rem; box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06); margin-top: 1rem; }
        .status-badge-success { display: inline-flex; align-items: center; gap: 6px; background-color: #DCFCE7; color: #166534; padding: 8px 12px; border-radius: 6px; font-weight: 600; margin-bottom: 15px; }
        .status-badge-warning { display: inline-flex; align-items: center; gap: 6px; background-color: #FEF3C7; color: #92400E; padding: 8px 12px; border-radius: 6px; font-weight: 600; margin-bottom: 15px; }
    </style>
""", unsafe_allow_html=True)

# 4. Estado de Sesión para Persistencia Segura de la API Key
if 'api_key_valid' not in st.session_state:
    st.session_state['api_key_valid'] = False
    st.session_state['api_key'] = ""

# --- BARRA LATERAL (Sidebar) ---
# --- BARRA LATERAL (Sidebar) ---
with st.sidebar:
    st.markdown("<div class='section-title'><i class='material-icons'>settings</i> Entorno MLOps</div>", unsafe_allow_html=True)
    
    # 1. Lógica inteligente: Buscar en Secrets primero (Entorno de Producción)
    if "GEMINI_API_KEY" in st.secrets and not st.session_state.get('api_key_valid'):
        # Lógica inteligente: Buscar en Secrets primero (Entorno de Producción)
    if "GEMINI_API_KEY" in st.secrets and not st.session_state.get('api_key_valid'):
        st.session_state['api_key'] = st.secrets["GEMINI_API_KEY"]
        st.session_state['api_key_valid'] = True
        st.session_state['api_key_valid'] = True

    # 2. Renderizado de la Interfaz
    if not st.session_state.get('api_key_valid'):
        # Solo se muestra si no hay Secrets (ej. corriendo en tu PC local sin configurar)
        temp_key = st.text_input("Google AI Studio API Key:", type="password", help="Pega tu API Key y presiona Enter")
        if temp_key:
            st.session_state['api_key'] = temp_key
            st.session_state['api_key_valid'] = True
            st.rerun() 
    else:
        st.success("Conexión segura establecida.")
        if st.button("Desconectar API", use_container_width=True):
            st.session_state['api_key_valid'] = False
            st.session_state['api_key'] = ""
            st.rerun()

# --- ENCABEZADO PRINCIPAL ---
st.markdown("""
    <div class="header-box">
        <h1 class="main-title"><i class="material-icons" style="font-size: 2.8rem; color: #2563EB;">transform</i> Transpilador de Arquitectura de Código</h1>
        <p class="sub-title">Pipeline de Migración de Paradigmas: Imperativo (C++) hacia Funcional Estricto (Scala) — <b>Equipo HABA</b></p>
    </div>
""", unsafe_allow_html=True)

# Bloqueo si no hay llave
if not st.session_state['api_key_valid']:
    st.markdown("""
        <div style="text-align: center; padding: 4rem; color: #64748B;">
            <i class="material-icons" style="font-size: 4rem; color: #CBD5E1;">lock</i>
            <h3>Autenticación Requerida</h3>
            <p>Por favor, ingrese su API Key en el panel lateral para habilitar el motor de inferencia.</p>
        </div>
    """, unsafe_allow_html=True)
    st.stop() 

# --- BANCO DE EJEMPLOS ---
EJEMPLOS = {
    "Selecciona un algoritmo matemático predefinido...": "",
    "1. Sucesión de Fibonacci (Recursividad Clásica)": "#include <iostream>\n\nint fibonacci(int n) {\n    if (n <= 1) return n;\n    return fibonacci(n - 1) + fibonacci(n - 2);\n}\n\nint main() {\n    int termino = 9;\n    std::cout << \"Fibonacci de \" << termino << \" es: \" << fibonacci(termino) << std::endl;\n    return 0;\n}",
    "2. Factorial de un Número (Bucle Imperativo)": "#include <iostream>\n\nint main() {\n    int numero = 5;\n    long long factorial = 1;\n    \n    for(int i = 1; i <= numero; ++i) {\n        factorial *= i;\n    }\n    \n    std::cout << \"Factorial de \" << numero << \" = \" << factorial;\n    return 0;\n}"
}

# Selector de Plantillas
st.markdown("<div class='section-title'><i class='material-icons'>snippet_folder</i> Plantillas de Código Estándar</div>", unsafe_allow_html=True)
seleccion = st.selectbox("Plantillas", options=list(EJEMPLOS.keys()), label_visibility="collapsed")
codigo_a_mostrar = EJEMPLOS[seleccion] if seleccion != "Selecciona un algoritmo matemático predefinido..." else ""

st.markdown("<br>", unsafe_allow_html=True)

# --- ÁREA DE TRABAJO (Doble Panel) ---
col1, col2 = st.columns(2)

with col1:
    st.markdown("<div class='section-title'><i class='material-icons'>code</i> Código Fuente (C++)</div>", unsafe_allow_html=True)
    codigo_input = st.text_area("Editor C++", value=codigo_a_mostrar, height=350, label_visibility="collapsed")
    btn_traducir = st.button("EJECUTAR TRANSPILACIÓN AST")

with col2:
    st.markdown("<div class='section-title'><i class='material-icons'>terminal</i> Código Generado (Scala)</div>", unsafe_allow_html=True)
    contenedor_scala = st.empty()

# --- LÓGICA DE INFERENCIA ANIMADA ---
if btn_traducir:
    if not codigo_input.strip():
        st.error("El buffer de entrada no contiene código.")
    else:
        # --- LÓGICA DE INFERENCIA ANIMADA (CON MATERIAL ICONS) ---
        with st.status("Iniciando Pipeline de Transpilación AST...", expanded=True) as status:
            try:
                st.markdown("<span style='display:flex; align-items:center; gap:8px;'><i class='material-icons' style='color:#64748B;'>file_download</i> 1. Capturando código fuente (C++)...</span>", unsafe_allow_html=True)
                time.sleep(0.6)
                
                st.markdown("<span style='display:flex; align-items:center; gap:8px;'><i class='material-icons' style='color:#8B5CF6;'>psychology</i> 2. Ensamblando contexto y Few-Shot Prompts...</span>", unsafe_allow_html=True)
                time.sleep(0.6)
                
                # Usamos el icono 'sync' o 'api' para representar procesamiento continuo
                st.markdown("<span style='display:flex; align-items:center; gap:8px;'><i class='material-icons' style='color:#3B82F6;'>sync</i> 3. Ejecutando inferencia Serverless (Gemini API)...</span>", unsafe_allow_html=True)
                
                # Inicializar API
                client = genai.Client(api_key=st.session_state['api_key'])
                
                instruccion_sistema = (
                    "Eres un transpilador de arquitectura de software optimizado para el equipo HABA. "
                    "Tu tarea es traducir código fuente de C++ a Scala. "
                    "Debes destruir los bucles mutables imperativos (for/while) y reemplazarlos por "
                    "recursividad o funciones de orden superior de Scala (.map, .fold, .sum). "
                    "REGLA CRÍTICA: Debes formatear el código Scala generado usando saltos de línea (\\n).\n\n"
                    "--- EJEMPLOS DE ENTRENAMIENTO (FEW-SHOT) ---\n"
                    "Ejemplo 1 (Input C++):\n"
                    "int suma = 0;\nfor(int i=1; i<=3; i++) { suma += i; }\n\n"
                    "Ejemplo 1 (Output Scala):\n"
                    "val suma = (1 to 3).sum\n\n"
                    "Ejemplo 2 (Input C++):\n"
                    "void saludar(int n) {\n  for(int i=0; i<n; i++) {\n    cout << \"Hola\";\n  }\n}\n\n"
                    "Ejemplo 2 (Output Scala):\n"
                    "def saludar(n: Int): Unit = {\n  (0 until n).foreach(_ => println(\"Hola\"))\n}\n"
                    "--------------------------------------------\n"
                    "Ahora, traduce el siguiente código del usuario siguiendo este patrón funcional:"
                )

                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=f"Traduce este código imperativo a Scala funcional:\n\n{codigo_input}",
                    config=types.GenerateContentConfig(
                        system_instruction=instruccion_sistema,
                        temperature=0.1,
                        response_mime_type="application/json",
                        response_schema=SchemaTraductorHABA, 
                    ),
                )
                
                st.markdown("<span style='display:flex; align-items:center; gap:8px;'><i class='material-icons' style='color:#10B981;'>security</i> 4. Validando estructura estricta del JSON (Pydantic)...</span>", unsafe_allow_html=True)
                time.sleep(0.6)
                
                # Guardar respuesta exitosa
                st.session_state['res_haba'] = response.parsed
                
                st.markdown("<span style='display:flex; align-items:center; gap:8px;'><i class='material-icons' style='color:#F59E0B;'>auto_awesome</i> 5. Renderizando arquitectura destino...</span>", unsafe_allow_html=True)
                time.sleep(0.4)
                
                status.update(label="Transpilación completada con éxito", state="complete", expanded=False)

            except Exception as e:
                status.update(label="Error en el Pipeline", state="error", expanded=True)
                st.error(f"Se produjo un fallo en la conexión: {e}")

# Mostrar el Código Scala
if 'res_haba' in st.session_state:
    contenedor_scala.code(st.session_state['res_haba'].codigo_scala, language='scala')
else:
    contenedor_scala.markdown("""
        <div style="height: 350px; border: 2px dashed #CBD5E1; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: #94A3B8;">
            Esperando buffer de código...
        </div>
    """, unsafe_allow_html=True)

# --- PANEL DE MÉTRICAS ---
if 'res_haba' in st.session_state:
    st.markdown("<br><div class='section-title'><i class='material-icons'>analytics</i> Panel de Control de Calidad de Software</div>", unsafe_allow_html=True)
    data = st.session_state['res_haba']
    tasa = data.tasa_componibilidad_estimada
    
    if tasa >= 90:
        st.markdown(f"""
            <div class='feedback-card'>
                <div class='status-badge-success'>
                    <i class='material-icons'>check_circle</i> COMPILABILIDAD ÓPTIMA ({tasa}%)
                </div>
                <p style="color: #475569; line-height: 1.6;"><b>Análisis del Transpilador:</b> {data.analisis_cambios}</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class='feedback-card'>
                <div class='status-badge-warning'>
                    <i class='material-icons'>warning</i> REVISIÓN DE TIPOS REQUERIDA ({tasa}%)
                </div>
                <p style="color: #475569; line-height: 1.6;"><b>Advertencia del Transpilador:</b> {data.analisis_cambios}</p>
            </div>
        """, unsafe_allow_html=True)