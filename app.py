import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="BI Dashboard - PT Santapan Nusantara Retail", page_icon="📊", layout="wide")

df = pd.read_csv("marketing_campaign_segmented.csv")

st.title("📊 Customer Personality & 4P Marketing Intelligence Dashboard")
st.markdown("**PT Santapan Nusantara Retail** | Analisis Hubungan *People, Product, Promotion, dan Place*")
st.divider()

# Sidebar Filter Interaktif
st.sidebar.header("🎛️ Filter Interaktif")
selected_segmen = st.sidebar.multiselect("Pilih Segmen Pelanggan:", sorted(df['Customer_Segment'].unique()), default=sorted(df['Customer_Segment'].unique()))
selected_edu = st.sidebar.multiselect("Tingkat Pendidikan (Education):", sorted(df['Education'].unique()), default=sorted(df['Education'].unique()))
selected_marital = st.sidebar.multiselect("Status Pernikahan (Marital Status):", sorted(df['Marital_Status'].unique()), default=sorted(df['Marital_Status'].unique()))
selected_children = st.sidebar.multiselect("Jumlah Anak (Total Children):", sorted(df['Total_Children'].unique()), default=sorted(df['Total_Children'].unique()))
min_inc, max_inc = int(df['Income'].min()), int(df['Income'].max())
selected_income = st.sidebar.slider("Rentang Pendapatan Tahunan (Income):", min_inc, max_inc, (min_inc, max_inc))

df_filtered = df[
    (df['Customer_Segment'].isin(selected_segmen)) &
    (df['Education'].isin(selected_edu)) &
    (df['Marital_Status'].isin(selected_marital)) &
    (df['Total_Children'].isin(selected_children)) &
    (df['Income'].between(selected_income[0], selected_income[1]))
]

if df_filtered.empty:
    st.warning("Tidak ada data sesuai filter. Silakan perluas kriteria filter.")
    st.stop()

# 5 Kartu KPI Utama
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Total Pelanggan", f"{len(df_filtered):,}")
kpi2.metric("Total Nilai Belanja", f"${df_filtered['Total_Spending'].sum():,.0f}")
kpi3.metric("Rata-Rata Belanja", f"${df_filtered['Total_Spending'].mean():,.1f}")
kpi4.metric("Rata-Rata Pendapatan", f"${df_filtered['Income'].mean():,.0f}")
kpi5.metric("Campaign Response Rate", f"{df_filtered['Response'].mean() * 100:.1f}%")
st.divider()

# 6 Visualisasi Interaktif 4P
col1, col2 = st.columns(2)
with col1:
    st.subheader("1. People vs Product: Pendapatan & Segmen vs Belanja")
    st.plotly_chart(px.scatter(df_filtered, x="Income", y="Total_Spending", color="Customer_Segment", hover_data=["Education", "Marital_Status", "Total_Children"]), use_container_width=True)

with col2:
    st.subheader("2. Product: Total Belanja per Kategori Produk")
    prod_map = {'MntWines': 'Wines', 'MntMeatProducts': 'Meat', 'MntGoldProds': 'Gold', 'MntFishProducts': 'Fish', 'MntSweetProducts': 'Sweet', 'MntFruits': 'Fruits'}
    prod_df = df_filtered[list(prod_map.keys())].sum().rename(index=prod_map).reset_index()
    prod_df.columns = ['Kategori', 'Total Belanja']
    st.plotly_chart(px.bar(prod_df.sort_values('Total Belanja'), x="Total Belanja", y="Kategori", orientation="h", text_auto=".2s", color="Total Belanja", color_continuous_scale="Tealgrn"), use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    st.subheader("3. People x Product: Rata-Rata Belanja Produk per Segmen")
    seg_prod = df_filtered.groupby('Customer_Segment')[list(prod_map.keys())].mean().rename(columns=prod_map).reset_index().melt(id_vars='Customer_Segment', var_name='Kategori', value_name='Rata_Rata_Belanja')
    st.plotly_chart(px.bar(seg_prod, x="Customer_Segment", y="Rata_Rata_Belanja", color="Kategori", barmode="group"), use_container_width=True)

with col4:
    st.subheader("4. Promotion: Acceptance Rate Kampanye (Cmp 1-5 vs Response)")
    cmp_cols = ['AcceptedCmp1', 'AcceptedCmp2', 'AcceptedCmp3', 'AcceptedCmp4', 'AcceptedCmp5', 'Response']
    cmp_rates = (df_filtered[cmp_cols].mean() * 100).reset_index()
    cmp_rates.columns = ['Kampanye', 'Acceptance Rate (%)']
    st.plotly_chart(px.bar(cmp_rates, x="Kampanye", y="Acceptance Rate (%)", text=cmp_rates['Acceptance Rate (%)'].round(2).astype(str) + '%', color="Acceptance Rate (%)", color_continuous_scale="Oranges"), use_container_width=True)

col5, col6 = st.columns(2)
with col5:
    st.subheader("5. Place: Rata-Rata Transaksi per Kanal & Segmen")
    place_map = {'NumStorePurchases': 'Toko Fisik', 'NumWebPurchases': 'Situs Web', 'NumCatalogPurchases': 'Katalog', 'NumDealsPurchases': 'Transaksi Diskon'}
    seg_place = df_filtered.groupby('Customer_Segment')[list(place_map.keys())].mean().rename(columns=place_map).reset_index().melt(id_vars='Customer_Segment', var_name='Kanal', value_name='Rata_Rata_Transaksi')
    st.plotly_chart(px.bar(seg_place, x="Customer_Segment", y="Rata_Rata_Transaksi", color="Kanal", barmode="stack"), use_container_width=True)

with col6:
    st.subheader("6. Place: Kunjungan Web Bulanan vs Pembelian Web")
    st.plotly_chart(px.scatter(df_filtered, x="NumWebVisitsMonth", y="NumWebPurchases", color="Customer_Segment", size="NumDealsPurchases", hover_data=["Income", "Total_Spending"]), use_container_width=True)

st.divider()
st.subheader("💡 Ringkasan Insight Utama, Korelasi vs Kausalitas & Faktor Pengganggu (Confounder)")
st.markdown("""
1. **People → Product & Place:** Segmen *Champions* (pendapatan tinggi, minim anak) mendominasi belanja produk **Wines** & **Meat** via **Toko Fisik** & **Katalog** (*confounder*: jumlah anak `Total_Children`).
2. **Promotion → Product:** Responden kampanye (`Response = 1`) mencatat rata-rata belanja lebih tinggi, namun dipengaruhi *confounder* tingkat pendapatan (`Income`) dan lama berlangganan (`Customer_Tenure_Days`).
3. **Place → Promotion:** Kunjungan situs web (`NumWebVisitsMonth`) berkorelasi negatif dengan total belanja namun positif dengan pembelian diskon (`NumDealsPurchases`) (*confounder*: sensitivitas harga).
""")
