import streamlit as st
from scrapping import scrape_reviews
from preprocessing import preprocess_pipeline
import plotly.express as px
from summarizing import ai
import pandas as pd
import time

st.set_page_config(
    page_title="Dashboard Utama",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"  # ⬅️ sidebar disembunyikan
)

st.set_page_config(page_title="Dashboard Utama", page_icon="🏠", layout="wide")

st.title("GMAPS SCRAPPER")
Link = st.text_input(label="Masukkan link lokasi dengan format https://maps.app.goo.gl/fJ5EtNuAefC2Azzb6")

if st.button(label="Klik Disini"):
    progress_text = st.empty()
    progress_text.text("Scrapping . . .")
    loading = st.progress(0)

    for percent_complete in range(10):
        time.sleep(0.01)
        loading.progress(percent_complete + 1)

    # Scrapping
    df, Nama_Tempat = scrape_reviews(Link, 100)
    loading.progress(30)

    # Preprocessing
    progress_text.text("Preprocessing . . .")
    x, y = preprocess_pipeline(df)
    loading.progress(60)

    df['Sentimen'] = y
    st.write(f"Hasil Scrapping Gmaps di : **{Nama_Tempat}**")
    st.dataframe(df, hide_index=True)

    # Ringkasan AI
    df_ai = pd.DataFrame(df['Review'])
    df_ai = pd.concat([df_ai.head(15), df_ai.iloc[len(df_ai)//2 - 7: len(df_ai)//2 + 8], df_ai.tail(15)])
    df_ai.reset_index(drop=True, inplace=True)

    progress_text.text("Summarizing . . .")
    summary = ai(" ".join(df["Review"].tolist()))
    loading.progress(90)
    st.write(summary)
    loading.progress(100)

    time.sleep(2)

    progress_text.empty()
    loading.empty()

    # --- Diagram pie ---
    df_pie = df['Sentimen'].value_counts().reset_index()
    df_pie.columns = ["Sentimen", "Jumlah"]

    fig_pie = px.pie(
        df_pie,
        names="Sentimen",
        values="Jumlah",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set1,
        title="Proporsi Review Positif vs Negatif"
    )

    df_line = df['Bintang'].value_counts().reset_index()
    df_line.columns = ['Bintang', 'Jumlah']

    # Urutan manual sesuai keinginan
    urutan_bintang = ['⭐', '⭐⭐', '⭐⭐⭐', '⭐⭐⭐⭐', '⭐⭐⭐⭐⭐']

    # Sort manual pakai pandas
    df_line['Bintang'] = pd.Categorical(df_line['Bintang'], categories=urutan_bintang, ordered=True)
    df_line = df_line.sort_values('Bintang')

    fig_line = px.line(
        df_line, 
        x = 'Bintang',
        y = 'Jumlah', 
        markers = True,
        title = 'Ini adalah Line Chart'
    ) 

    col1, col2, col3 = st.columns(3)
    with col1:
        st.plotly_chart(fig_line)
    with col2:
        st.plotly_chart(fig_pie)
    with col3:
        st.write("Hai, Aku Annas")





