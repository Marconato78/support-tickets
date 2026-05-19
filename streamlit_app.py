import datetime
import random

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

# Mostrar el título y la descripción de la aplicación.
st.set_page_config(page_title="Tickets de soporte", page_icon="🎫")
st.title("🎫 Tickets de soporte")
st.write(
    """
    Esta aplicación muestra cómo puedes construir una herramienta interna en Streamlit. Aquí,
    estamos implementando un flujo de trabajo de tickets de soporte. El usuario puede crear
    un ticket, editar tickets existentes y visualizar algunas estadísticas.
    """
)

# Crear un DataFrame aleatorio de Pandas con tickets existentes.
if "df" not in st.session_state:

    # Establecer semilla para reproducibilidad.
    np.random.seed(42)

    # Crear descripciones ficticias de incidencias.
    issue_descriptions = [
        "Problemas de conectividad de red en la oficina",
        "La aplicación de software se bloquea al iniciar",
        "La impresora no responde a los comandos de impresión",
        "Caída del servidor de correo electrónico",
        "Fallo en la copia de seguridad de datos",
        "Problemas de autenticación de inicio de sesión",
        "Degradación del rendimiento del sitio web",
        "Vulnerabilidad de seguridad identificada",
        "Fallo de hardware en la sala de servidores",
        "Empleado sin acceso a archivos compartidos",
        "Fallo de conexión a la base de datos",
        "La aplicación móvil no sincroniza datos",
        "Problemas con el sistema telefónico VoIP",
        "Problemas de conexión VPN para empleados remotos",
        "Actualizaciones del sistema causando problemas de compatibilidad",
        "El servidor de archivos se está quedando sin espacio de almacenamiento",
        "Alertas del sistema de detección de intrusiones",
        "Errores en el sistema de gestión de inventario",
        "Los datos de clientes no cargan en el CRM",
        "La herramienta de colaboración no envía notificaciones",
    ]

    # Generar el DataFrame con 100 filas/tickets.
    data = {
        "ID": [f"TICKET-{i}" for i in range(1100, 1000, -1)],
        "Issue": np.random.choice(issue_descriptions, size=100),
        "Status": np.random.choice(["Abierto", "En progreso", "Cerrado"], size=100),
        "Priority": np.random.choice(["Alta", "Media", "Baja"], size=100),
        "Date Submitted": [
            datetime.date(2023, 6, 1) + datetime.timedelta(days=random.randint(0, 182))
            for _ in range(100)
        ],
    }
    df = pd.DataFrame(data)

    # Guardar el DataFrame en el estado de sesión (un objeto tipo diccionario que persiste
    # entre ejecuciones de la página). Esto asegura que nuestros datos se mantengan cuando
    # la aplicación se actualiza.
    st.session_state.df = df


# Mostrar una sección para añadir un nuevo ticket.
st.header("Añadir un ticket")

# Estamos añadiendo tickets mediante un `st.form` y algunos widgets de entrada. Si los widgets
# se utilizan dentro de un formulario, la aplicación solo se volverá a ejecutar una vez que
# se pulse el botón de envío.
with st.form("add_ticket_form"):
    issue = st.text_area("Describe la incidencia")
    priority = st.selectbox("Prioridad", ["Alta", "Media", "Baja"])
    submitted = st.form_submit_button("Enviar")

if submitted:
    # Crear un DataFrame para el nuevo ticket y añadirlo al DataFrame almacenado
    # en el estado de sesión.
    recent_ticket_number = int(max(st.session_state.df.ID).split("-")[1])
    today = datetime.datetime.now().strftime("%m-%d-%Y")
    df_new = pd.DataFrame(
        [
            {
                "ID": f"TICKET-{recent_ticket_number+1}",
                "Issue": issue,
                "Status": "Abierto",
                "Priority": priority,
                "Date Submitted": today,
            }
        ]
    )

    # Mostrar un pequeño mensaje de éxito.
    st.write("¡Ticket enviado! Aquí están los detalles del ticket:")
    st.dataframe(df_new, use_container_width=True, hide_index=True)
    st.session_state.df = pd.concat([df_new, st.session_state.df], axis=0)

# Mostrar sección para visualizar y editar tickets existentes en una tabla.
st.header("Tickets existentes")
st.write(f"Número de tickets: `{len(st.session_state.df)}`")

st.info(
    "Puedes editar los tickets haciendo doble clic en una celda. Observa cómo los gráficos "
    "de abajo se actualizan automáticamente. También puedes ordenar la tabla haciendo clic "
    "en los encabezados de las columnas.",
    icon="✍️",
)

# Mostrar el DataFrame de tickets con `st.data_editor`. Esto permite al usuario editar
# las celdas de la tabla. Los datos editados se devuelven como un nuevo DataFrame.
edited_df = st.data_editor(
    st.session_state.df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Status": st.column_config.SelectboxColumn(
            "Estado",
            help="Estado del ticket",
            options=["Abierto", "En progreso", "Cerrado"],
            required=True,
        ),
        "Priority": st.column_config.SelectboxColumn(
            "Prioridad",
            help="Prioridad",
            options=["Alta", "Media", "Baja"],
            required=True,
        ),
    },
    # Deshabilitar la edición de las columnas ID y Date Submitted.
    disabled=["ID", "Date Submitted"],
)

# Mostrar algunas métricas y gráficos sobre los tickets.
st.header("Estadísticas")

# Mostrar métricas lado a lado usando `st.columns` y `st.metric`.
col1, col2, col3 = st.columns(3)
num_open_tickets = len(st.session_state.df[st.session_state.df.Status == "Abierto"])
col1.metric(label="Número de tickets abiertos", value=num_open_tickets, delta=10)
col2.metric(label="Tiempo de primera respuesta (horas)", value=5.2, delta=-1.5)
col3.metric(label="Tiempo medio de resolución (horas)", value=16, delta=2)

# Mostrar dos gráficos de Altair usando `st.altair_chart`.
st.write("")
st.write("##### Estado de los tickets por mes")
status_plot = (
    alt.Chart(edited_df)
    .mark_bar()
    .encode(
        x="month(Date Submitted):O",
        y="count():Q",
        xOffset="Status:N",
        color="Status:N",
    )
    .configure_legend(
        orient="bottom", titleFontSize=14, labelFontSize=14, titlePadding=5
    )
)
st.altair_chart(status_plot, use_container_width=True, theme="streamlit")

st.write("##### Prioridades actuales de los tickets")
priority_plot = (
    alt.Chart(edited_df)
    .mark_arc()
    .encode(theta="count():Q", color="Priority:N")
    .properties(height=300)
    .configure_legend(
        orient="bottom", titleFontSize=14, labelFontSize=14, titlePadding=5
    )
)
st.altair_chart(priority_plot, use_container_width=True, theme="streamlit")
