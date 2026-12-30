import os
from datetime import date
from urllib.parse import quote
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Agendamiento - Peluquería", page_icon="💇‍♀️", layout="centered")

ARCHIVO_TURNOS = "turnos.csv"
MI_WHATSAPP = "595972843692"  
CLAVE_ADMIN = "1987"          

HORARIOS_DISPONIBLES = [
    "08:00", "09:00", "10:00", "11:00",
    "13:00", "14:00", "15:00", "16:00", "17:00", "18:00", "19:00", 
]


SERVICIOS = {
    "Coloración global": {"duracion": "6 hs", "precio": "Estimado Gs. 600.000"},
    "Coloración en gorro": {"duracion": "4 hs", "precio": "Estimado Gs. 400.000"},
    "Retoque de raíz": {"duracion": "2 hs", "precio": "Estimado Gs. 200.000"},
    "Tratamiento capilar (hidratación / nutrición / reconstrución con ozono)": {"duracion": "1 hs 30 min", "precio": "Estimado Gs. 100.000"},
    "Corte de cabello": {"duracion": "45 min", "precio": "Estimado Gs. 60.000"},
    "Lavado/planchita normal": {"duracion": "1 h", "precio": "Estimado Gs. 40.000"},
    "Lavado/planchita especial": {"duracion": "1 h", "precio": "Estimado Gs. 60.000"},
    "Peinados (social / evento / brushing)": {"duracion": "1 h", "precio": "Estimado Gs. 80.000"},
    "Maquillaje (social / evento)": {"duracion": "1 h", "precio": "Estimado Gs. 100.000"},
    "Combo Maquillaje + Peinado": {"duracion": "2 hs", "precio": "Estimado Gs. 160.000"},
    "Perfilado de cejas / henna": {"duracion": "30 min", "precio": "Estimado Gs. 35.000"},
    "Limpieza facial":  {"duracion": "30 min", "precio": "Estimado Gs. 30.000"},
    "Terapia capilar/diagnóstico del cuero cabelludo": {"duracion": "1 hs 30 min ", "precio": "Estimado Gs. 200.000"},
}

def cargar_turnos():
    if os.path.exists(ARCHIVO_TURNOS):
        return pd.read_csv(ARCHIVO_TURNOS, dtype=str)
    return pd.DataFrame(columns=["Fecha", "Hora", "Servicio", "Nombre", "Telefono", "Notas"])

def guardar_turno(fecha, hora, servicio, nombre, telefono, notas):
    df = cargar_turnos()
    nuevo = pd.DataFrame([{
        "Fecha": str(fecha),
        "Hora": hora,
        "Servicio": servicio,
        "Nombre": nombre,
        "Telefono": telefono,
        "Notas": notas
    }])
    df = pd.concat([df, nuevo], ignore_index=True)
    df.to_csv(ARCHIVO_TURNOS, index=False)

if os.path.exists("logo_viky.png"):
    st.image("logo_viky.png", width=150)

st.title("💇‍♀️ Agendamiento de Turnos")
st.write("Reserva tu horario de forma rápida y sencilla.")

tab_reservar, tab_admin = st.tabs(["Reservar turno", "Agenda (Admin)"])

with tab_reservar:
    df = cargar_turnos()

    servicio = st.selectbox("Selecciona el servicio", list(SERVICIOS.keys()))
    info = SERVICIOS[servicio]
    st.caption(f"⏱️ Duración estimada: **{info['duracion']}** | 💰 Precio: **{info['precio']}**")

    fecha = st.date_input("Elige la fecha", min_value=date.today())

    ocupados = df[df["Fecha"] == str(fecha)]["Hora"].tolist()
    libres = [h for h in HORARIOS_DISPONIBLES if h not in ocupados]

    if not libres:
        st.warning("No quedan horarios disponibles para esta fecha. Por favor elige otro día.")
    else:
        hora = st.selectbox("Horarios disponibles", libres)
        nombre = st.text_input("Tu nombre y apellido")
        telefono = st.text_input("Tu número de WhatsApp (ej. 0981...)")
        notas = st.text_area("Observaciones (opcional)", placeholder="Ej: largo del cabello, tono deseado, tipo de evento...")
        # --- SECCIÓN DE MEDIOS DE PAGO ---
        st.subheader("💳 Medios de pago")
        metodo_pago = st.radio(
            "Selecciona cómo deseas abonar:",
            ["Efectivo en el local", "Transferencia bancaria / Alias", "Tarjeta en el local"]
        )

        if metodo_pago == "Transferencia bancaria / Alias":
            st.info(
                "*Datos para transferencia:*\n"
                "- *Banco:* Banco Familiar\n"
                "- *Titular:* Victoria Casco\n"
                "- *Alias (C.I.):* 4433021\n\n"
                "📌 Por favor, envía el comprobante al confirmar tu turno por WhatsApp."
            )    
        if st.button("Confirmar agendamiento", type="primary"):
            if not nombre.strip() or not telefono.strip():
                st.error("Por favor completa tu nombre y tu número de WhatsApp.")
            else:
                guardar_turno(fecha, hora, servicio, nombre.strip(), telefono.strip(), notas.strip())
                st.success(f"¡Turno reservado para el **{fecha}** a las **{hora}**!")

                mensaje = (
                    f"Hola! Acabo de agendar un turno:\n"
                    f"- Servicio: {servicio} ({info['precio']})\n"
                    f"- Fecha: {fecha}\n"
                    f"- Hora: {hora}\n"
                    f"- Nombre: {nombre.strip()}\n"
                    f"- Notas: {notas.strip() or 'Ninguna'}\n"
                    f"- Forma de pago: {metodo_pago}"
                )
                url_wa = f"https://wa.me/{MI_WHATSAPP}?text={quote(mensaje)}"
                st.link_button("📲 Enviar comprobante por WhatsApp", url_wa)

with tab_admin:
    clave = st.text_input("Contraseña de administrador", type="password")
    if clave == CLAVE_ADMIN:
        df = cargar_turnos()
        if df.empty:
            st.info("Todavía no hay turnos agendados.")
        else:
            filtro_fecha = st.date_input("Filtrar por fecha (opcional)", value=None)
            vista = df if filtro_fecha is None else df[df["Fecha"] == str(filtro_fecha)]
            vista = vista.sort_values(by=["Fecha", "Hora"]).reset_index(drop=True)
            st.dataframe(vista, width='stretch')

            st.divider()
            st.subheader("Cancelar un turno")
            opciones_borrar = [
                f"{row['Fecha']} {row['Hora']} - {row['Nombre']} ({row['Servicio']})"
                for _, row in df.iterrows()
            ]
            seleccion = st.selectbox("Selecciona el turno a eliminar", opciones_borrar)
            if st.button("Eliminar turno"):
                idx = opciones_borrar.index(seleccion)
                df = df.drop(df.index[idx]).reset_index(drop=True)
                df.to_csv(ARCHIVO_TURNOS, index=False)
                st.success("Turno eliminado. Recargando...")
                st.rerun()