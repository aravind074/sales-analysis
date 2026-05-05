"""
app.py — Sales Performance Dashboard (Streamlit)
Power BI equivalent with drill-through filters and real-time KPI cards.
Run: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import subprocess, sys

st.set_page_config(page_title="Sales Performance Dashboard",
                   page_icon="📊", layout="wide")

# ── Generate data if missing ──────────────────────────────────
DATA = Path('data/clean_sales_data.csv')
if not DATA.exists():
    subprocess.run([sys.executable, 'data/generate_sales_data.py'], check=True)
    subprocess.run([sys.executable, 'scripts/data_cleaning.py'],    check=True)

@st.cache_data
def load() -> pd.DataFrame:
    return pd.read_csv(DATA, parse_dates=['order_date'])

df = load()

# ── Sidebar Filters (Power BI drill-through equivalent) ───────
st.sidebar.title("🔍 Filters")
years      = sorted(df['year'].unique())
sel_year   = st.sidebar.multiselect("Year", years, default=years)
regions    = sorted(df['region'].unique())
sel_region = st.sidebar.multiselect("Region", regions, default=regions)
cats       = sorted(df['category'].unique())
sel_cat    = st.sidebar.multiselect("Category", cats, default=cats)
segs       = sorted(df['customer_segment'].unique())
sel_seg    = st.sidebar.multiselect("Customer Segment", segs, default=segs)

filtered = df[
    df['year'].isin(sel_year) &
    df['region'].isin(sel_region) &
    df['category'].isin(sel_cat) &
    df['customer_segment'].isin(sel_seg)
]

# ── Header ────────────────────────────────────────────────────
st.title("📊 Sales Performance Dashboard")
st.caption("Power Query cleaned · 10+ KPI metrics · Regional & Category drill-through")

# ── KPI Row 1 ─────────────────────────────────────────────────
st.subheader("💡 Key Performance Indicators")
k1, k2, k3, k4, k5 = st.columns(5)
total_rev    = filtered['sales'].sum()
total_profit = filtered['profit'].sum()
margin       = total_profit / total_rev * 100 if total_rev else 0
avg_order    = filtered.groupby('order_id')['sales'].sum().mean()
return_rate  = filtered['returns'].mean() * 100

k1.metric("Total Revenue",    f"${total_rev:,.0f}")
k2.metric("Total Profit",     f"${total_profit:,.0f}")
k3.metric("Profit Margin",    f"{margin:.1f}%")
k4.metric("Avg Order Value",  f"${avg_order:,.0f}")
k5.metric("Return Rate",      f"{return_rate:.1f}%")

# ── KPI Row 2 ─────────────────────────────────────────────────
k6, k7, k8, k9, k10 = st.columns(5)
total_orders    = filtered['order_id'].nunique()
total_qty       = int(filtered['quantity'].sum())
top_region      = filtered.groupby('region')['sales'].sum().idxmax() if len(filtered) else 'N/A'
top_category    = filtered.groupby('category')['sales'].sum().idxmax() if len(filtered) else 'N/A'
profitable_pct  = filtered['is_profitable'].mean() * 100 if len(filtered) else 0

k6.metric("Total Orders",      f"{total_orders:,}")
k7.metric("Quantity Sold",     f"{total_qty:,}")
k8.metric("Top Region",        top_region)
k9.metric("Top Category",      top_category)
k10.metric("Profitable Orders",f"{profitable_pct:.0f}%")

st.divider()

# ── Row 1: Monthly Trend + Category Revenue ───────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("📈 Monthly Revenue Trend")
    monthly = (filtered.groupby(filtered['order_date'].dt.to_period('M'))
               .agg(sales=('sales','sum'), profit=('profit','sum'))
               .reset_index())
    monthly['order_date'] = monthly['order_date'].dt.to_timestamp()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly['order_date'], y=monthly['sales'],
                             mode='lines', fill='tozeroy', name='Revenue',
                             line=dict(color='steelblue', width=2)))
    fig.add_trace(go.Scatter(x=monthly['order_date'], y=monthly['profit'],
                             mode='lines', name='Profit', yaxis='y2',
                             line=dict(color='coral', width=2, dash='dash')))
    fig.update_layout(yaxis2=dict(overlaying='y', side='right'),
                      legend=dict(orientation='h'), height=320,
                      margin=dict(t=10,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🏷️ Revenue by Category")
    cat_rev = filtered.groupby('category')['sales'].sum().sort_values(ascending=True)
    fig = px.bar(cat_rev.reset_index(), x='sales', y='category',
                 orientation='h', color='sales', color_continuous_scale='Blues',
                 labels={'sales':'Revenue ($)', 'category':''},
                 height=320)
    fig.update_layout(coloraxis_showscale=False, margin=dict(t=10,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

# ── Row 2: Regional Heatmap + Segment Pie ─────────────────────
col3, col4 = st.columns([2, 1])

with col3:
    st.subheader("🗺️ Regional Performance Heatmap")
    pivot = filtered.pivot_table(
        values='sales', index='region', columns='category', aggfunc='sum'
    ).fillna(0) / 1e3
    fig = px.imshow(pivot, text_auto='.0f', color_continuous_scale='YlOrRd',
                    labels=dict(color='Sales ($K)'), aspect='auto', height=320)
    fig.update_layout(margin=dict(t=10,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("👥 Customer Segment")
    seg = filtered.groupby('customer_segment')['sales'].sum()
    fig = px.pie(seg.reset_index(), values='sales', names='customer_segment',
                 color_discrete_sequence=px.colors.qualitative.Pastel, height=320)
    fig.update_layout(margin=dict(t=10,b=40,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

# ── Row 3: Quarterly Growth + Discount vs Profit ──────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("📅 Quarterly Revenue Growth")
    qtr = filtered.groupby(['year','quarter'])['sales'].sum().reset_index()
    qtr['label'] = qtr['year'].astype(str) + ' ' + qtr['quarter']
    fig = px.bar(qtr, x='label', y='sales', color='year',
                 labels={'sales':'Revenue ($)','label':'Quarter'},
                 color_continuous_scale='Viridis', height=320)
    fig.update_layout(showlegend=False, margin=dict(t=10,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

with col6:
    st.subheader("🎯 Discount vs. Profit Impact")
    sample = filtered.sample(min(500, len(filtered)), random_state=42)
    fig = px.scatter(sample, x='discount', y='profit', color='category',
                     opacity=0.5, labels={'discount':'Discount Rate','profit':'Profit ($)'},
                     height=320)
    fig.add_hline(y=0, line_dash='dash', line_color='red', annotation_text='Break-even')
    fig.update_layout(margin=dict(t=10,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

# ── Top Sales Reps ────────────────────────────────────────────
st.subheader("🏆 Top 10 Sales Representatives")
reps = (filtered.groupby('sales_rep')
        .agg(revenue=('sales','sum'), orders=('order_id','nunique'), profit=('profit','sum'))
        .assign(margin=lambda x: (x['profit']/x['revenue']*100).round(1))
        .nlargest(10,'revenue').reset_index())
reps['revenue_fmt'] = reps['revenue'].apply(lambda x: f'${x:,.0f}')
reps['profit_fmt']  = reps['profit'].apply(lambda x: f'${x:,.0f}')
st.dataframe(reps[['sales_rep','revenue_fmt','orders','profit_fmt','margin']]
             .rename(columns={'sales_rep':'Rep','revenue_fmt':'Revenue',
                              'orders':'Orders','profit_fmt':'Profit','margin':'Margin %'}),
             use_container_width=True, hide_index=True)

# ── Raw Data Table ────────────────────────────────────────────
with st.expander("📋 View Raw Data"):
    st.dataframe(filtered.head(500), use_container_width=True)
    st.download_button("⬇️ Download Filtered Data",
                       filtered.to_csv(index=False), "sales_filtered.csv", "text/csv")

st.caption("Built with Streamlit + Plotly · Sales Performance Dashboard Portfolio Project")
