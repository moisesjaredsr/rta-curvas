import streamlit as st
import pandas as pd
import io
import plotly.express as px

# Configuración de la página con el nuevo título
st.set_page_config(page_title="MJ Analizador de Curvas R/T", layout="wide")

# --- BLOQUE PARA OCULTAR MENÚ Y HEADER (Antichismosos) ---
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)
# ---------------------------------------------------------

st.title("MJ Analizador de Curvas R/T")

# --- FUNCIONES DE SOPORTE ---

def parse_spectral_data(uploaded_file):
    """
    Lee archivos .txt de espectrometría (R/T).
    Estructura esperada:
    Línea 1: Nombre (ej. "1T - RawData")
    Línea 2: Encabezados (ej. "Wavelength nm.", "T%")
    Línea 3+: Datos separados por coma
    """
    try:
        # Leemos el archivo saltando la primera fila (skiprows=1)
        # Esto hace que "Wavelength nm." y "T%"/"R%" sean los encabezados
        df = pd.read_csv(uploaded_file, skiprows=1)
        
        # Validamos que tenga al menos 2 columnas
        if len(df.columns) >= 2:
            # Renombramos internamente a X y Z para mantener la compatibilidad 
            # con el resto de tu lógica de gráficas y Excel
            # Columna 0 (Wavelength) -> X
            # Columna 1 (Porcentaje) -> Z
            df.columns = ['X', 'Z']
            return df
        else:
            st.error(f"El archivo {uploaded_file.name} no tiene el formato de columnas esperado.")
            return None

    except Exception as e:
        st.error(f"Error leyendo {uploaded_file.name}: {e}")
        return None

def generate_combined_excel(data_dict, chart_title="Comparativa General"):
    """
    Genera un Excel con TODAS las series y una gráfica combinada.
    """
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        workbook = writer.book
        sheet_name = 'Datos Combinados'
        worksheet = workbook.add_worksheet(sheet_name)
        
        # Crear objeto de gráfica
        chart = workbook.add_chart({'type': 'scatter', 'subtype': 'straight'})
        
        # Escribir datos columna por columna (Lado a lado)
        col_idx = 0
        
        for name, df in data_dict.items():
            # Escribir encabezados
            worksheet.write(0, col_idx, f"X - {name}")
            worksheet.write(0, col_idx + 1, f"Z - {name}")
            
            # Escribir datos
            for row_num, (x, z) in enumerate(zip(df['X'], df['Z'])):
                worksheet.write(row_num + 1, col_idx, x)
                worksheet.write(row_num + 1, col_idx + 1, z)
            
            # Agregar serie a la gráfica
            max_row = len(df)
            chart.add_series({
                'name':       name,
                'categories': [sheet_name, 1, col_idx, max_row, col_idx],     # Eje X
                'values':     [sheet_name, 1, col_idx + 1, max_row, col_idx + 1], # Eje Y
                'line':       {'width': 1.25},
            })
            
            col_idx += 2 # Mover 2 columnas a la derecha para el siguiente archivo

        # Configuración final de la gráfica Excel
        chart.set_title({'name': chart_title})
        chart.set_x_axis({'name': 'Longitud de Onda (nm)'}) # Etiqueta por defecto ajustada
        chart.set_y_axis({'name': 'Porcentaje (%)'})       # Etiqueta por defecto ajustada
        
        # Insertar gráfica grande en el Excel
        worksheet.insert_chart('A10', chart, {'x_scale': 2.5, 'y_scale': 2.5})
        
    return output.getvalue()

def generate_single_excel(df, filename):
    """Genera Excel para un solo archivo."""
    return generate_combined_excel({filename: df}, chart_title=f"Gráfica de {filename}")

# --- INTERFAZ PRINCIPAL ---

# 1. Carga de Archivos (Aceptamos .txt y .csv ahora)
uploaded_files = st.file_uploader("Sube tus archivos .txt de Curvas R/T aquí", 
                                  type=['txt', 'csv'], 
                                  accept_multiple_files=True)

if uploaded_files:
    # --- PRE-PROCESAMIENTO ---
    all_data = {} 
    
    for up_file in uploaded_files:
        # Usamos la nueva función de parseo
        df = parse_spectral_data(up_file)
        if df is not None:
            all_data[up_file.name] = df

    if all_data:
        st.divider()
        
        # --- SECCIÓN 1: GRÁFICA GENERAL Y PERSONALIZACIÓN ---
        st.subheader("📊 Gráfica General Comparativa")
        
        # Controles de Personalización (Valores por defecto ajustados para Curvas R/T)
        with st.expander("🎨 Personalizar Gráfica General", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                title_x = st.text_input("Etiqueta Eje X", "Longitud de Onda (nm)")
            with c2:
                title_y = st.text_input("Etiqueta Eje Y", "Porcentaje (%)")
            with c3:
                invert_global = st.checkbox("🔄 Invertir Ejes (Global)", help="Intercambia Longitud de Onda vs %")

        # Preparar datos para Plotly
        combined_df_list = []
        for name, df in all_data.items():
            temp_df = df.copy()
            if invert_global:
                temp_df = temp_df.rename(columns={'X': 'Z', 'Z': 'X'})
            
            temp_df['Archivo'] = name 
            combined_df_list.append(temp_df)
        
        big_df = pd.concat(combined_df_list)

        # Generar Gráfica Interactiva
        fig = px.line(big_df, x='X', y='Z', color='Archivo', 
                      title="Comparativa Espectral R/T",
                      labels={'X': title_x, 'Z': title_y, 'Archivo': 'Muestra'})
        
        fig.update_layout(height=500, template="plotly_white")
        fig.update_traces(mode="lines", hovertemplate=None)
        fig.update_layout(hovermode="x unified")
        
        st.plotly_chart(fig, use_container_width=True)

        # Botón Descarga Excel GENERAL
        data_export = {}
        for name, df in all_data.items():
            if invert_global:
                df_inv = df.rename(columns={'X': 'Z_temp', 'Z': 'X_temp'})
                data_export[name] = df_inv.rename(columns={'Z_temp': 'Z', 'X_temp': 'X'})[['X','Z']]
            else:
                data_export[name] = df

        excel_global = generate_combined_excel(data_export, chart_title="Comparativa General R/T")
        
        col_dwn, _ = st.columns([1, 4])
        with col_dwn:
            st.download_button(
                label="📥 Descargar Excel con TODAS las curvas",
                data=excel_global,
                file_name="Reporte_Curvas_RT.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

        st.divider()

        # --- SECCIÓN 2: GRÁFICAS ESPECÍFICAS (OCULTAS) ---
        with st.expander("📂 Ver Gráficas Individuales", expanded=False):
            st.info("Detalles individuales por archivo.")
            
            for name, df in all_data.items():
                st.markdown(f"#### 📄 {name}")
                
                col_ctrl, col_viz = st.columns([1, 3])
                
                with col_ctrl:
                    inv_local = st.checkbox("Intercambiar Ejes", key=f"inv_{name}")
                    
                    if inv_local:
                        df_plot = df.rename(columns={'X': 'Z_temp', 'Z': 'X_temp'})
                        df_plot = df_plot.rename(columns={'Z_temp': 'Z', 'X_temp': 'X'})[['X','Z']]
                    else:
                        df_plot = df
                    
                    excel_single = generate_single_excel(df_plot, name)
                    st.download_button(
                        label="📥 Descargar Excel",
                        data=excel_single,
                        file_name=f"{name.split('.')[0]}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key=f"btn_{name}"
                    )

                with col_viz:
                    fig_small = px.line(df_plot, x='X', y='Z')
                    fig_small.update_layout(xaxis_title="Wavelength", yaxis_title="%", 
                                            showlegend=False, height=300, margin=dict(l=0,r=0,t=0,b=0))
                    st.plotly_chart(fig_small, use_container_width=True)
                
                st.write("---")

else:
    st.info("Sube archivos .txt de curvas R/T para visualizar.")
