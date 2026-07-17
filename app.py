import streamlit as st
import folium
from streamlit_folium import st_folium
import geopandas as gpd

# ==========================================
# 1. KONFIGURASI HALAMAN STREAMLIT
# ==========================================
st.set_page_config(
    page_title="Keadilan Spasial PKL Malang",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🗺️ Peta Interaktif Keadilan Spasial Akses Bahan Baku PKL Kota Malang")
st.markdown("---")

# Sidebar Informasi Utama (Bappeda & Dinas Koperasi UMKM)
with st.sidebar:
    st.header("📊 Ringkasan Eksekutif")
    st.markdown("""
    Berdasarkan analisis spasial menggunakan metode *buffer* jangkauan 3 KM dan *overlay*, 
    ditemukan wilayah pinggiran Kota Malang mengalami pertumbuhan klaster PKL yang pesat namun berada di area *blank spot*.
    
    **Rekomendasi Kebijakan:**
    Pembangunan **"Pasar Satelit"** direkomendasikan pada titik-titik strategis di tengah klaster *blank spot* untuk memotong rantai distribusi bahan baku pelaku UMKM.
    """)
    st.info("💡 **Petunjuk:** Gunakan panel kontrol di pojok kanan atas peta untuk menyalakan/mematikan layer.")

# ==========================================
# 2. LOAD DATA GEOJSON DARI FOLDER DATA
# ==========================================
@st.cache_data
def load_spatial_data():
    pasar = gpd.read_file("data/pasar.geojson")
    buffer_3km = gpd.read_file("data/buffer_3km.geojson")
    pkl_terlayani = gpd.read_file("data/pkl_terlayani.geojson")
    pkl_blankspot = gpd.read_file("data/pkl_blankspot.geojson")
    rekomendasi = gpd.read_file("data/rekomendasi_satelit.geojson")
    return pasar, buffer_3km, pkl_terlayani, pkl_blankspot, rekomendasi

df_pasar, df_buffer, df_terlayani, df_blankspot, df_rekomendasi = load_spatial_data()

# ==========================================
# 3. KARTOGRAFI & STYLING MAP (FOLIUM)
# ==========================================
# Inisialisasi peta dasar (CartoDB Positron)
m = folium.Map(location=[-7.9797, 112.6304], zoom_start=13, tiles="CartoDB positron")

# --- a. Buffer 3 KM: Poligon Transparan Biru Muda (Aman Pakai GeoJson karena Poligon) ---
folium.GeoJson(
    df_buffer,
    name="Buffer Jangkauan Pasar (3 KM)",
    style_function=lambda x: {
        'fillColor': '#a5c9eb', 
        'color': '#3182bd', 
        'weight': 1.5, 
        'fillOpacity': 0.3
    }
).add_to(m)

# --- b. Klaster PKL Terlayani: Loop Marker Bulat Hijau ---
fg_terlayani = folium.FeatureGroup(name="Klaster PKL Terlayani")
for _, row in df_terlayani.iterrows():
    if row.geometry is None:
        continue
    coords = [row.geometry.y, row.geometry.x]
    
    popup_html = f"""
    <div style='font-family: Arial, sans-serif; min-width: 180px;'>
        <h4 style='margin:0 0 5px 0; color:#2ca02c;'>🟩 {row['Nama_Kawas']}</h4>
        <b>Jumlah PKL:</b> {row['Jumlah_PKL']}<br>
        <b>Status Akses:</b> {row['Status']}
    </div>
    """
    folium.Marker(
        location=coords,
        popup=folium.Popup(popup_html, max_width=300),
        icon=folium.Icon(color='green', icon='circle', prefix='fa'),
        tooltip=f"{row['Nama_Kawas']} ({row['Status']})"
    ).add_to(fg_terlayani)
fg_terlayani.add_to(m)

# --- c. Blank Spot: Loop Marker Segitiga Peringatan Merah ---
fg_blankspot = folium.FeatureGroup(name="Blank Spot (PKL di Luar Jangkauan)")
for _, row in df_blankspot.iterrows():
    if row.geometry is None:
        continue
    coords = [row.geometry.y, row.geometry.x]
    
    popup_html = f"""
    <div style='font-family: Arial, sans-serif; min-width: 180px;'>
        <h4 style='margin:0 0 5px 0; color:#d62728;'>🟥 {row['Nama_Kawas']}</h4>
        <b>Jumlah PKL:</b> {row['Jumlah_PKL']}<br>
        <b>Status Akses:</b> {row['Status']}
    </div>
    """
    folium.Marker(
        location=coords,
        popup=folium.Popup(popup_html, max_width=300),
        icon=folium.Icon(color='red', icon='exclamation-triangle', prefix='fa'),
        tooltip=f"{row['Nama_Kawas']} ({row['Status']})"
    ).add_to(fg_blankspot)
fg_blankspot.add_to(m)

# --- d. Pasar Tradisional: Marker Biru Laut (CadetBlue) ---
fg_pasar = folium.FeatureGroup(name="Pasar Tradisional Aktif")
for _, row in df_pasar.iterrows():
    if row.geometry is None:
        continue
    coords = [row.geometry.y, row.geometry.x] 
    
    popup_html = f"""
    <div style='font-family: Arial, sans-serif; min-width: 180px;'>
        <h4 style='margin:0 0 5px 0; color:#3182bd;'>🍏 {row['name']}</h4>
        <b>Jam Operasional:</b> {row['Jam_Operas']}<br>
        <b>Kapasitas:</b> {row['Kapasitas']} Pedagang
    </div>
    """
    folium.Marker(
        location=coords,
        popup=folium.Popup(popup_html, max_width=300),
        icon=folium.Icon(color='cadetblue', icon='shop', prefix='fa'),
        tooltip=row['name']
    ).add_to(fg_pasar)
fg_pasar.add_to(m)

# --- e. Lokasi Rekomendasi Pasar Satelit: Marker Bintang Orange ---
fg_rekomendasi = folium.FeatureGroup(name="Rekomendasi Pasar Satelit")
for _, row in df_rekomendasi.iterrows():
    if row.geometry is None:
        continue
    coords = [row.geometry.y, row.geometry.x]
    
    popup_html_rec = f"""
    <div style='font-family: Arial, sans-serif; min-width: 200px;'>
        <h4 style='margin:0 0 5px 0; color:#e65c00;'>⭐ Rekomendasi Pasar Satelit</h4>
        <b>Alasan Pemilihan:</b> {row['Alasan']}
    </div>
    """
    folium.Marker(
        location=coords,
        popup=folium.Popup(popup_html_rec, max_width=300),
        icon=folium.Icon(color='orange', icon='star', prefix='fa'),
        tooltip="Usulan Pasar Satelit Baru"
    ).add_to(fg_rekomendasi)
fg_rekomendasi.add_to(m)

# ==========================================
# 4. INTERAKTIVITAS (LAYER CONTROL & RENDER)
# ==========================================
# Layer Control Checkbox di pojok kanan atas peta web
folium.LayerControl(position='topright', collapsed=False).add_to(m)

# Render Peta Utama ke Interface Streamlit
st_folium(m, width=1100, height=600)

# Legenda di bawah peta
st.markdown("### 🔑 Legenda Peta")
col1, col2, col3, col4 = st.columns(4)
col1.markdown("🔵 **Pasar Tradisional:** Pasar aktif pagi hari (Marker Biru Laut).")
col2.markdown("🟦 **Buffer 3 KM:** Batas aman jangkauan distribusi suplai.")
col3.markdown("🟩 **Klaster PKL Terlayani:** Kelompok PKL masuk radius aman.")
col4.markdown("⭐ **Pasar Satelit:** Usulan lokasi intervensi baru di tengah area Blank Spot.")