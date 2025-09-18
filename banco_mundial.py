
import requests
import pandas as pd
from fpdf import FPDF

# Indicadores clave del Banco Mundial para México
INDICATORS = {
    "PIB (USD)": "NY.GDP.MKTP.CD",  # Producto Interno Bruto (USD)
    "Crecimiento PIB (%)": "NY.GDP.MKTP.KD.ZG",  # Crecimiento anual del PIB (%)
    "Inflación (%)": "FP.CPI.TOTL.ZG",  # Inflación anual (%)
    "Balanza comercial (USD)": "NE.EXP.GNFS.CD",  # Exportaciones de bienes y servicios (USD)
    "Desempleo (%)": "SL.UEM.TOTL.ZS"  # Tasa de desempleo (%)
}

COUNTRY_CODE = "MX"
START_YEAR = 2010
END_YEAR = 2025

def fetch_indicator(indicator_code):
    url = f"http://api.worldbank.org/v2/country/{COUNTRY_CODE}/indicator/{indicator_code}?date={START_YEAR}:{END_YEAR}&format=json&per_page=100"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    if not data or len(data) < 2:
        return pd.DataFrame()
    records = data[1]
    df = pd.DataFrame(records)
    df = df[["date", "value"]]
    df = df.dropna()
    df["date"] = df["date"].astype(int)
    return df.sort_values("date")

def fetch_all_indicators():
    dfs = {}
    for name, code in INDICATORS.items():
        df = fetch_indicator(code)
        dfs[name] = df
    return dfs

def export_to_pdf(dfs, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Indicadores económicos clave de México (Banco Mundial)", ln=True, align='C')
    pdf.ln(5)
    for name, df in dfs.items():
        pdf.set_font("Arial", size=10)
        pdf.cell(0, 8, name, ln=True)
        pdf.set_font("Arial", size=8)
        pdf.cell(30, 8, "Año", border=1)
        pdf.cell(50, 8, "Valor", border=1)
        pdf.ln()
        for _, row in df.iterrows():
            pdf.cell(30, 8, str(row["date"]), border=1)
            pdf.cell(50, 8, f"{row['value']:.2f}" if pd.notnull(row['value']) else "", border=1)
            pdf.ln()
        pdf.ln(4)
    pdf.output(filename)
    print(f"PDF generado: {filename}")

if __name__ == "__main__":
    dfs = fetch_all_indicators()
    export_to_pdf(dfs, "indicadores_mexico.pdf")