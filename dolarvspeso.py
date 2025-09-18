import requests
import pandas as pd
from datetime import datetime
from fpdf import FPDF

import matplotlib.pyplot as plt

API_URL = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/SF63528/datos/2023-09-18/2025-09-18"
TOKEN = "1be7957ad162c209a2908692720f598a1947c95022a0a2c61ee44cfcdf4d0deb" 

def fetch_data():
    headers = {"Bmx-Token": TOKEN}
    response = requests.get(API_URL, headers=headers)
    response.raise_for_status()
    data = response.json()
    series = data['bmx']['series'][0]['datos']
    df = pd.DataFrame(series)
    df['fecha'] = pd.to_datetime(df['fecha'])
    df['dato'] = pd.to_numeric(df['dato'], errors='coerce')
    return df

def plot_data(df, freq):
    if freq == 'D':
        df_grouped = df
    elif freq == 'M':
        df_grouped = df.resample('M', on='fecha').mean()
    elif freq == 'Y':
        df_grouped = df.resample('Y', on='fecha').mean()
    else:
        print("Frecuencia no válida. Usa 'D', 'M' o 'Y'.")
        return

    plt.figure(figsize=(10, 5))
    plt.plot(df_grouped['fecha'] if freq == 'D' else df_grouped.index, df_grouped['dato'], marker='o')
    plt.title(f"Serie SF63528 ({'Diario' if freq=='D' else 'Mensual' if freq=='M' else 'Anual'})")
    plt.xlabel("Fecha")
    plt.ylabel("Valor")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# Nueva función para exportar los datos limpios a PDF
def export_to_pdf(df, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 10, "Datos limpios de la serie SF63528", ln=True, align='C')
    pdf.ln(5)
    pdf.set_font("Arial", size=8)
    # Encabezados
    pdf.cell(40, 8, "Fecha", border=1)
    pdf.cell(40, 8, "Valor", border=1)
    pdf.ln()
    # Filas
    for _, row in df.iterrows():
        pdf.cell(40, 8, row['fecha'].strftime('%Y-%m-%d'), border=1)
        pdf.cell(40, 8, f"{row['dato']:.4f}" if pd.notnull(row['dato']) else "", border=1)
        pdf.ln()
    pdf.output(filename)
    print(f"PDF generado: {filename}")
    
def main():
    df = fetch_data()
    print("Opciones de frecuencia: D (día), M (mes), Y (año)")
    freq = input("Selecciona la frecuencia para mostrar los datos (D/M/Y): ").strip().upper()
    plot_data(df, freq)
    export_to_pdf(df, "datos_limpios.pdf")

if __name__ == "__main__":
    main()