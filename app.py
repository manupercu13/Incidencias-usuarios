import streamlit as st
import csv
import os
import pandas as pd
from datetime import datetime

# ==========================================
# CONFIGURACIÓN DE ACCESO PRIVADO
# ==========================================
ARCHIVO_CSV = "registros_incidencias.csv"
CLAVE_ADMIN = "Admin2026"  # <-- Cambia esta contraseña por la que prefieras

# Configuración de la página
st.set_page_config(page_title="Registro de Incidencias", page_icon="🎫", layout="centered")

# Inicializar variable de sesión para mantener visible el último ticket generado
if "ultimo_ticket" not in st.session_state:
    st.session_state.ultimo_ticket = None

# Estilos CSS completos con la paleta #4A2574, #7B3FA0 y #F5C4AF
st.markdown("""
    <style>
    /* Fondo general de la página */
    .stApp {
        background-color: #F5C4AF;
    }
    
    /* Contenedor del formulario */
    [data-testid="stForm"] {
        background-color: #FFFFFF;
        border: 2px solid #7B3FA0;
        border-radius: 12px;
        padding: 25px;
        box-shadow: 0 4px 12px rgba(74, 37, 116, 0.15);
    }

    /* Títulos y etiquetas */
    h1 {
        color: #4A2574 !important;
        font-weight: 800;
        text-align: center;
    }
    .subtitulo {
        color: #4A2574;
        text-align: center;
        font-size: 16px;
        margin-bottom: 20px;
        font-weight: 500;
    }
    label, .stMarkdown p {
        color: #4A2574 !important;
        font-weight: 600 !important;
    }

    /* Botón de Guardar Registro */
    div[data-testid="stFormSubmitButton"] > button {
        background-color: #4A2574 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.7rem 1.5rem !important;
        font-size: 16px !important;
        font-weight: bold !important;
        width: 100% !important;
        transition: 0.3s ease !important;
    }
    div[data-testid="stFormSubmitButton"] > button:hover {
        background-color: #7B3FA0 !important;
        color: #F5C4AF !important;
    }

    /* Botón de descarga CSV dentro del panel privado */
    div[data-testid="stDownloadButton"] > button {
        background-color: #4A2574 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        width: 100% !important;
        font-weight: 600 !important;
    }
    div[data-testid="stDownloadButton"] > button:hover {
        background-color: #7B3FA0 !important;
        color: #F5C4AF !important;
    }

    /* Tarjeta donde se muestra el Ticket generado */
    .ticket-card {
        background-color: #4A2574;
        border: 3px solid #7B3FA0;
        border-radius: 12px;
        padding: 25px;
        text-align: center;
        margin-top: 25px;
        box-shadow: 0 6px 15px rgba(74, 37, 116, 0.25);
    }
    .ticket-card h3 {
        color: #F5C4AF !important;
        margin: 0 0 10px 0;
        font-size: 18px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .ticket-numero {
        background-color: #7B3FA0;
        color: #FFFFFF;
        font-size: 30px;
        font-weight: 800;
        padding: 12px 24px;
        border-radius: 8px;
        display: inline-block;
        letter-spacing: 2px;
        border: 1px dashed #F5C4AF;
    }
    .ticket-detalle {
        color: #FFFFFF;
        font-size: 14px;
        margin-top: 12px;
        opacity: 0.95;
    }
    </style>
""", unsafe_allow_html=True)

# Función para generar el ticket correlativo (TKT-20260001, TKT-20260002...)
def generar_ticket_correlativo():
    anio_actual = datetime.now().strftime("%Y")
    prefijo = f"TKT-{anio_actual}"
    ultimo_correlativo = 0

    if os.path.isfile(ARCHIVO_CSV):
        with open(ARCHIVO_CSV, mode="r", encoding="utf-8-sig") as archivo:
            lector = list(csv.reader(archivo, delimiter=";"))
            if len(lector) > 1:
                for fila in reversed(lector[1:]):
                    if fila and fila[0].startswith(prefijo):
                        try:
                            numero_extraido = int(fila[0].replace(prefijo, ""))
                            ultimo_correlativo = numero_extraido
                            break
                        except ValueError:
                            continue

    siguiente_numero = ultimo_correlativo + 1
    return f"{prefijo}{siguiente_numero:04d}"

# Función para guardar los datos en el CSV
def guardar_en_csv(fila):
    archivo_existe = os.path.isfile(ARCHIVO_CSV)
    with open(ARCHIVO_CSV, mode="a", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo, delimiter=";")
        if not archivo_existe:
            escritor.writerow(["Ticket", "Fecha y Hora", "DNI o CE", "Tipo de credencial", "Inconveniente", "Comentarios"])
        escritor.writerow(fila)

# Encabezado
st.title("🎫 Registro de Inconvenientes")
st.markdown('<p class="subtitulo">Complete los campos para generar su número de ticket</p>', unsafe_allow_html=True)

# Formulario público
with st.form("formulario_incidencias", clear_on_submit=True):
    dni_ce = st.text_input("1. DNI o CE:", max_chars=12, placeholder="Ej. 71234567")
    
    tipo_credencial = st.selectbox(
        "2. Tipo de credencial:",
        ["SGC Pronto", "Zytrust", "Ventapp", "Geopronto"]
    )
    
    inconveniente = st.selectbox(
        "3. Inconveniente:",
        ["Sin credenciales", "Contraseña incorrecta", "OTP no autorizado", "Sin marca Wow"]
    )

    comentarios = st.text_area(
        "4. Comentarios:",
        placeholder="Ingrese detalles adicionales, usuario, teléfono o cualquier observación...",
        height=100
    )
    
    submitted = st.form_submit_button("Guardar Registro")

    if submitted:
        if not dni_ce.strip():
            st.session_state.ultimo_ticket = None
            st.error("⚠️ Por favor, ingrese un número de DNI o CE válido.")
        else:
            try:
                numero_ticket = generar_ticket_correlativo()
                fecha_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                comentario_limpio = " ".join(comentarios.split()) if comentarios.strip() else "Sin comentarios"
                
                nueva_fila = [numero_ticket, fecha_hora, dni_ce.strip(), tipo_credencial, inconveniente, comentario_limpio]
                guardar_en_csv(nueva_fila)
                
                st.session_state.ultimo_ticket = {
                    "numero": numero_ticket,
                    "dni": dni_ce.strip(),
                    "credencial": tipo_credencial,
                    "inconveniente": inconveniente,
                    "comentarios": comentario_limpio
                }
            except PermissionError:
                st.error("❌ Error: Cierra el archivo 'registros_incidencias.csv' en Excel antes de guardar.")
            except Exception as e:
                st.error(f"❌ Error inesperado al guardar: {e}")

# Mostrar el Ticket generado
if st.session_state.ultimo_ticket:
    t = st.session_state.ultimo_ticket
    st.markdown(f"""
        <div class="ticket-card">
            <h3>✅ Registro Guardado - Número de Ticket</h3>
            <div class="ticket-numero">{t['numero']}</div>
            <div class="ticket-detalle">
                Documento: <strong>{t['dni']}</strong> | Credencial: <strong>{t['credencial']}</strong> | Motivo: <strong>{t['inconveniente']}</strong><br>
                Comentarios: <em>{t['comentarios']}</em>
            </div>
        </div>
    """, unsafe_allow_html=True)

# ==========================================
# ACCESO OCULTO PARA ADMINISTRADOR
# ==========================================
st.markdown("<br><br>", unsafe_allow_html=True)
with st.expander("🔒 Administración"):
    clave_ingresada = st.text_input("Contraseña de acceso:", type="password", key="clave_admin_input")
    
    if clave_ingresada == CLAVE_ADMIN:
        if os.path.isfile(ARCHIVO_CSV):
            st.success("✅ Acceso concedido")
            
            # Mostrar vista previa de los registros
            df_registros = pd.read_csv(ARCHIVO_CSV, sep=";", dtype=str)
            st.dataframe(df_registros, use_container_width=True, hide_index=True)
            
            # Botón de descarga privado
            with open(ARCHIVO_CSV, "rb") as file:
                st.download_button(
                    label="📥 Descargar base de datos (CSV)",
                    data=file,
                    file_name="registros_incidencias.csv",
                    mime="text/csv"
                )
        else:
            st.info("Aún no se han registrado tickets.")
    elif clave_ingresada != "":
        st.error("Contraseña incorrecta.")
