"""
scripts/kpi_analysis.py  —  Sales Performance Dashboard
Computes 10+ KPI metrics matching the Power BI dashboard specification.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from pathlib import Path

DATA      = Path('data/clean_sales_data.csv')
CHART_DIR = Path('notebooks/charts')
CHART_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style='whitegrid', palette='muted')
plt.rcParams['figure.dpi'] = 150

# ── Load ─────────────────────────────────────────────────────
def load() -> pd.DataFrame:
    return pd.read_csv(DATA, parse_dates=['order_date'])

# ── KPI Summary ───────────────────────────────────────────────
def kpi_summary(df: pd.DataFrame) -> dict:
    return {
        'Total Revenue ($)':       round(df['sales'].sum(), 2),
        'Total Profit ($)':        round(df['profit'].sum(), 2),
        'Overall Profit Margin':   f"{df['profit'].sum()/df['sales'].sum()*100:.1f}%",
        'Total Orders':            df['order_id'].nunique(),
        'Avg Order Value ($)':     round(df.groupby('order_id')['sales'].sum().mean(), 2),
        'Total Quantity Sold':     int(df['quantity'].sum()),
        'Top Region':              df.groupby('region')['sales'].sum().idxmax(),
        'Top Category':            df.groupby('category')['sales'].sum().idxmax(),
        'Return Rate':             f"{df['returns'].mean()*100:.1f}%",
        'Profitable Orders %':     f"{df['is_profitable'].mean()*100:.1f}%",
    }

# ── KPI 1: Revenue by Region ──────────────────────────────────
def plot_revenue_by_region(df: pd.DataFrame) -> None:
    data = df.groupby('region')['sales'].sum().sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(data.index, data.values, color=sns.color_palette('Blues_d', len(data)))
    ax.bar_label(bars, labels=[f'${v/1e3:.0f}K' for v in data.values], padding=5, fontsize=10)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'${x/1e3:.0f}K'))
    ax.set_title('Revenue by Region', fontsize=14, fontweight='bold')
    ax.set_xlabel('Total Sales ($)')
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi1_revenue_by_region.png')
    plt.close()

# ── KPI 2: Monthly Revenue Trend ─────────────────────────────
def plot_monthly_trend(df: pd.DataFrame) -> None:
    monthly = df.groupby(df['order_date'].dt.to_period('M')).agg(
        sales=('sales', 'sum'), profit=('profit', 'sum')
    ).reset_index()
    monthly['order_date'] = monthly['order_date'].dt.to_timestamp()

    fig, ax1 = plt.subplots(figsize=(12, 5))
    ax2 = ax1.twinx()
    ax1.fill_between(monthly['order_date'], monthly['sales'], alpha=0.25, color='steelblue')
    ax1.plot(monthly['order_date'], monthly['sales'], color='steelblue', lw=2, label='Revenue')
    ax2.plot(monthly['order_date'], monthly['profit'], color='coral', lw=2, ls='--', label='Profit')
    ax1.set_ylabel('Revenue ($)', color='steelblue')
    ax2.set_ylabel('Profit ($)', color='coral')
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'${x/1e3:.0f}K'))
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'${x/1e3:.0f}K'))
    lines = ax1.get_lines() + ax2.get_lines()
    ax1.legend(lines, [l.get_label() for l in lines], loc='upper left')
    ax1.set_title('Monthly Revenue & Profit Trend', fontsize=14, fontweight='bold')
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi2_monthly_trend.png')
    plt.close()

# ── KPI 3: Category-wise Performance ─────────────────────────
def plot_category_performance(df: pd.DataFrame) -> None:
    cat = df.groupby('category').agg(
        sales=('sales','sum'), profit=('profit','sum')
    ).assign(margin=lambda x: x['profit']/x['sales']*100).sort_values('sales', ascending=False)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    cat['sales'].plot(kind='bar', ax=axes[0], color=sns.color_palette('muted'), rot=30)
    axes[0].set_title('Revenue by Category', fontweight='bold')
    axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'${x/1e3:.0f}K'))
    axes[0].set_xlabel('')

    colors = ['#e74c3c' if m<15 else '#2ecc71' for m in cat['margin']]
    axes[1].barh(cat.index, cat['margin'], color=colors)
    axes[1].axvline(0, color='black', lw=0.8)
    axes[1].set_xlabel('Profit Margin (%)')
    axes[1].set_title('Profit Margin by Category', fontweight='bold')
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi3_category_performance.png')
    plt.close()

# ── KPI 4: Regional Performance Heatmap ──────────────────────
def plot_regional_heatmap(df: pd.DataFrame) -> None:
    pivot = df.pivot_table(values='sales', index='region', columns='category', aggfunc='sum') / 1e3
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.heatmap(pivot, annot=True, fmt='.0f', cmap='YlOrRd',
                linewidths=0.5, ax=ax, cbar_kws={'label': 'Sales ($K)'})
    ax.set_title('Sales ($K) — Region × Category Heatmap', fontsize=14, fontweight='bold')
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi4_regional_heatmap.png')
    plt.close()

# ── KPI 5: Customer Segment Breakdown ────────────────────────
def plot_segment_pie(df: pd.DataFrame) -> None:
    seg = df.groupby('customer_segment')['sales'].sum()
    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autos = ax.pie(seg.values, labels=seg.index,
                                   autopct='%1.1f%%', startangle=90,
                                   colors=sns.color_palette('pastel'))
    ax.set_title('Sales by Customer Segment', fontsize=14, fontweight='bold')
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi5_customer_segment.png')
    plt.close()

# ── KPI 6: Quarterly Revenue Growth ──────────────────────────
def plot_quarterly_growth(df: pd.DataFrame) -> None:
    qtr = df.groupby(['year', 'quarter'])['sales'].sum().reset_index()
    qtr['label'] = qtr['year'].astype(str) + ' ' + qtr['quarter']
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(qtr['label'], qtr['sales'], color=sns.color_palette('coolwarm', len(qtr)))
    ax.set_title('Quarterly Revenue', fontsize=14, fontweight='bold')
    ax.set_xlabel('Quarter')
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'${x/1e3:.0f}K'))
    plt.xticks(rotation=30)
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi6_quarterly_growth.png')
    plt.close()

# ── KPI 7: Top 10 Sales Reps ─────────────────────────────────
def plot_top_reps(df: pd.DataFrame) -> None:
    reps = df.groupby('sales_rep')['sales'].sum().nlargest(10).sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(reps.index, reps.values, color=sns.color_palette('viridis', 10))
    ax.bar_label(bars, labels=[f'${v/1e3:.0f}K' for v in reps.values], padding=5)
    ax.set_title('Top 10 Sales Representatives', fontsize=14, fontweight='bold')
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'${x/1e3:.0f}K'))
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi7_top_reps.png')
    plt.close()

# ── KPI 8: Discount vs Profit Scatter ────────────────────────
def plot_discount_profit(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    scatter = ax.scatter(df['discount'], df['profit'], alpha=0.3,
                         c=df['profit'].clip(-500, 2000), cmap='RdYlGn', s=15)
    plt.colorbar(scatter, ax=ax, label='Profit ($)')
    ax.axhline(0, color='black', lw=0.8, ls='--')
    ax.set_xlabel('Discount Rate')
    ax.set_ylabel('Profit ($)')
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(xmax=1))
    ax.set_title('Discount Rate vs. Profit — Impact Analysis', fontsize=14, fontweight='bold')
    fig.tight_layout()
    fig.savefig(CHART_DIR / 'kpi8_discount_profit.png')
    plt.close()

if __name__ == '__main__':
    df = load()
    kpis = kpi_summary(df)
    print("\n" + "="*50)
    print("  SALES DASHBOARD — KEY METRICS")
    print("="*50)
    for k, v in kpis.items():
        print(f"  {k:<30}: {v}")
    print("="*50)

    plot_revenue_by_region(df)
    plot_monthly_trend(df)
    plot_category_performance(df)
    plot_regional_heatmap(df)
    plot_segment_pie(df)
    plot_quarterly_growth(df)
    plot_top_reps(df)
    plot_discount_profit(df)
    print(f"\n✅ 8 KPI charts saved → {CHART_DIR}/")
