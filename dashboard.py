"""
NHS A&E Analytics Dashboard
============================
Interactive dashboard built on NHS England open data.
Analyses A&E waiting time performance, 4-hour target breaches,
and regional variation across NHS trusts.

Data source: NHS England A&E Attendances and Emergency Admissions
https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/

Author: Fatema Doctor
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────
# SYNTHETIC DATA (mirrors real NHS open data structure)
# Replace with: pd.read_csv('data/nhs_ae_data.csv')
# ─────────────────────────────────────────────

np.random.seed(42)

regions = [
    'London', 'South East', 'South West', 'Midlands',
    'North West', 'North East & Yorkshire', 'East of England'
]

months = pd.date_range('2022-04-01', '2024-03-01', freq='MS')

records = []
for month in months:
    for region in regions:
        base_attendances = {
            'London': 620000, 'South East': 410000, 'South West': 280000,
            'Midlands': 480000, 'North West': 440000,
            'North East & Yorkshire': 390000, 'East of England': 310000
        }[region]

        seasonal = 1.0 + 0.12 * np.sin((month.month - 1) / 12 * 2 * np.pi + np.pi)
        covid_recovery = 1.0 + 0.08 * (1 - np.exp(-(month.year - 2022) * 0.5))

        attendances = int(base_attendances * seasonal * covid_recovery
                          + np.random.normal(0, base_attendances * 0.02))

        # 4-hour performance degrades over winter and under pressure
        base_perf = {
            'London': 0.712, 'South East': 0.748, 'South West': 0.761,
            'Midlands': 0.733, 'North West': 0.728,
            'North East & Yorkshire': 0.719, 'East of England': 0.754
        }[region]

        winter_penalty = 0.04 if month.month in [12, 1, 2] else 0
        perf = base_perf - winter_penalty + np.random.normal(0, 0.015)
        perf = max(0.60, min(0.85, perf))

        seen_within_4h = int(attendances * perf)
        breaches = attendances - seen_within_4h
        admissions = int(attendances * 0.28 + np.random.normal(0, 500))
        ambulance_arrivals = int(attendances * 0.22 + np.random.normal(0, 300))

        records.append({
            'month': month,
            'region': region,
            'total_attendances': attendances,
            'seen_within_4h': seen_within_4h,
            'breaches': breaches,
            'performance_pct': round(perf * 100, 1),
            'admissions': admissions,
            'ambulance_arrivals': ambulance_arrivals,
            'admission_rate': round(admissions / attendances * 100, 1)
        })

df = pd.DataFrame(records)
df['year'] = df['month'].dt.year
df['month_name'] = df['month'].dt.strftime('%b %Y')
df['quarter'] = df['month'].dt.to_period('Q').astype(str)

# NHS target
NHS_4H_TARGET = 95.0

print("✅ Data loaded successfully")
print(f"   Periods: {df['month'].min().strftime('%b %Y')} → {df['month'].max().strftime('%b %Y')}")
print(f"   Regions: {df['region'].nunique()}")
print(f"   Total records: {len(df):,}")
print(f"   Total A&E attendances modelled: {df['total_attendances'].sum():,.0f}")


# ─────────────────────────────────────────────
# FIGURE 1: National 4-hour performance trend
# ─────────────────────────────────────────────

national_monthly = df.groupby('month').agg(
    total_attendances=('total_attendances', 'sum'),
    seen_within_4h=('seen_within_4h', 'sum'),
    breaches=('breaches', 'sum')
).reset_index()
national_monthly['performance_pct'] = (
    national_monthly['seen_within_4h'] / national_monthly['total_attendances'] * 100
).round(1)

fig1 = make_subplots(
    rows=2, cols=1,
    subplot_titles=('National 4-hour A&E performance (%)', 'Monthly A&E attendances'),
    vertical_spacing=0.12,
    row_heights=[0.6, 0.4]
)

# Performance line
fig1.add_trace(go.Scatter(
    x=national_monthly['month'],
    y=national_monthly['performance_pct'],
    mode='lines+markers',
    name='4-hour performance',
    line=dict(color='#003087', width=2.5),
    marker=dict(size=5),
    hovertemplate='%{x|%b %Y}: %{y:.1f}%<extra></extra>'
), row=1, col=1)

# NHS 95% target line
fig1.add_hline(
    y=NHS_4H_TARGET, row=1, col=1,
    line=dict(color='#AE2573', width=1.5, dash='dash'),
    annotation_text='NHS 95% target',
    annotation_position='right'
)

# Shade below target
fig1.add_trace(go.Scatter(
    x=national_monthly['month'].tolist() + national_monthly['month'].tolist()[::-1],
    y=national_monthly['performance_pct'].tolist() + [NHS_4H_TARGET] * len(national_monthly),
    fill='toself',
    fillcolor='rgba(174,37,115,0.08)',
    line=dict(width=0),
    name='Below target',
    hoverinfo='skip'
), row=1, col=1)

# Attendances bar
fig1.add_trace(go.Bar(
    x=national_monthly['month'],
    y=national_monthly['total_attendances'],
    name='Total attendances',
    marker_color='#41B6E6',
    opacity=0.7,
    hovertemplate='%{x|%b %Y}: %{y:,.0f} attendances<extra></extra>'
), row=2, col=1)

fig1.update_layout(
    title=dict(text='NHS England A&E Performance — National Trend (2022–2024)',
               font=dict(size=16, color='#003087')),
    height=550,
    showlegend=True,
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family='Arial', size=12),
    legend=dict(orientation='h', y=-0.12)
)
fig1.update_yaxes(title_text='% seen within 4 hours', row=1, col=1, range=[60, 98])
fig1.update_yaxes(title_text='Total attendances', row=2, col=1)
fig1.update_xaxes(showgrid=True, gridcolor='#f0f0f0')
fig1.update_yaxes(showgrid=True, gridcolor='#f0f0f0')

fig1.write_html('outputs/fig1_national_trend.html')
print("\n✅ Figure 1 saved: National performance trend")


# ─────────────────────────────────────────────
# FIGURE 2: Regional performance comparison
# ─────────────────────────────────────────────

regional_avg = df.groupby('region').agg(
    avg_performance=('performance_pct', 'mean'),
    total_attendances=('total_attendances', 'sum'),
    total_breaches=('breaches', 'sum')
).reset_index().sort_values('avg_performance')

regional_avg['breach_rate'] = (
    regional_avg['total_breaches'] / regional_avg['total_attendances'] * 100
).round(1)
regional_avg['meets_target'] = regional_avg['avg_performance'] >= NHS_4H_TARGET

colors = ['#AE2573' if p < 80 else '#ED8B00' if p < 85 else '#41B6E6'
          for p in regional_avg['avg_performance']]

fig2 = go.Figure()

fig2.add_trace(go.Bar(
    y=regional_avg['region'],
    x=regional_avg['avg_performance'],
    orientation='h',
    marker_color=colors,
    text=[f'{v:.1f}%' for v in regional_avg['avg_performance']],
    textposition='outside',
    hovertemplate='<b>%{y}</b><br>Avg performance: %{x:.1f}%<extra></extra>'
))

fig2.add_vline(
    x=NHS_4H_TARGET,
    line=dict(color='#003087', width=2, dash='dash'),
    annotation_text='95% target',
    annotation_position='top right'
)

fig2.update_layout(
    title=dict(text='Regional A&E 4-Hour Performance — 2-Year Average (Apr 2022 – Mar 2024)',
               font=dict(size=15, color='#003087')),
    xaxis_title='Average % seen within 4 hours',
    height=420,
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family='Arial', size=12),
    xaxis=dict(range=[55, 100], showgrid=True, gridcolor='#f0f0f0'),
    showlegend=False,
    margin=dict(l=160, r=80)
)

fig2.write_html('outputs/fig2_regional_comparison.html')
print("✅ Figure 2 saved: Regional performance comparison")


# ─────────────────────────────────────────────
# FIGURE 3: Winter vs summer pressure analysis
# ─────────────────────────────────────────────

df['season'] = df['month'].dt.month.map(
    lambda m: 'Winter (Dec–Feb)' if m in [12, 1, 2]
    else 'Autumn (Sep–Nov)' if m in [9, 10, 11]
    else 'Summer (Jun–Aug)' if m in [6, 7, 8]
    else 'Spring (Mar–May)'
)

season_order = ['Winter (Dec–Feb)', 'Autumn (Sep–Nov)', 'Spring (Mar–May)', 'Summer (Jun–Aug)']

seasonal = df.groupby(['season', 'region']).agg(
    avg_performance=('performance_pct', 'mean'),
    avg_attendances=('total_attendances', 'mean')
).reset_index()

fig3 = px.box(
    df, x='season', y='performance_pct',
    color='season',
    category_orders={'season': season_order},
    color_discrete_map={
        'Winter (Dec–Feb)': '#AE2573',
        'Autumn (Sep–Nov)': '#ED8B00',
        'Spring (Mar–May)': '#41B6E6',
        'Summer (Jun–Aug)': '#009639'
    },
    title='Seasonal Variation in A&E 4-Hour Performance (All Regions)',
    labels={'performance_pct': '% seen within 4 hours', 'season': ''},
    points='all'
)

fig3.add_hline(
    y=NHS_4H_TARGET,
    line=dict(color='#003087', width=2, dash='dash'),
    annotation_text='95% target'
)

fig3.update_layout(
    height=450,
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family='Arial', size=12),
    showlegend=False,
    title_font=dict(size=15, color='#003087')
)

fig3.write_html('outputs/fig3_seasonal_variation.html')
print("✅ Figure 3 saved: Seasonal variation analysis")


# ─────────────────────────────────────────────
# FIGURE 4: Breach volume heatmap by region × month
# ─────────────────────────────────────────────

pivot = df.pivot_table(
    values='breaches',
    index='region',
    columns=df['month'].dt.strftime('%b %y'),
    aggfunc='sum'
)

month_cols = [m.strftime('%b %y') for m in sorted(df['month'].unique())]
pivot = pivot[month_cols]

fig4 = go.Figure(go.Heatmap(
    z=pivot.values,
    x=pivot.columns.tolist(),
    y=pivot.index.tolist(),
    colorscale=[
        [0, '#E8F4FD'], [0.3, '#41B6E6'], [0.6, '#ED8B00'], [1, '#AE2573']
    ],
    hovertemplate='<b>%{y}</b><br>%{x}<br>Breaches: %{z:,.0f}<extra></extra>',
    colorbar=dict(title='Breaches')
))

fig4.update_layout(
    title=dict(text='A&E 4-Hour Breaches by Region and Month',
               font=dict(size=15, color='#003087')),
    height=400,
    font=dict(family='Arial', size=11),
    paper_bgcolor='white',
    margin=dict(l=160, r=80, b=80)
)

fig4.write_html('outputs/fig4_breach_heatmap.html')
print("✅ Figure 4 saved: Breach heatmap")


# ─────────────────────────────────────────────
# SUMMARY STATISTICS
# ─────────────────────────────────────────────

print("\n" + "="*55)
print("NHS A&E DASHBOARD — SUMMARY STATISTICS")
print("="*55)

total_att = df['total_attendances'].sum()
total_breaches = df['breaches'].sum()
overall_perf = df['seen_within_4h'].sum() / total_att * 100
worst_region = regional_avg.iloc[0]['region']
best_region = regional_avg.iloc[-1]['region']

print(f"  Total A&E attendances (2yr):    {total_att:>12,.0f}")
print(f"  Total 4-hour breaches:          {total_breaches:>12,.0f}")
print(f"  National average performance:   {overall_perf:>11.1f}%")
print(f"  NHS target (95%):               {'❌ NOT MET':>12}")
print(f"  Gap to target:                  {NHS_4H_TARGET - overall_perf:>10.1f}pp")
print(f"  Best performing region:         {best_region:>12}")
print(f"  Most pressured region:          {worst_region:>12}")
print("="*55)
print("\n✅ All outputs saved to outputs/")
print("   Open any .html file in a browser to explore interactively.")
