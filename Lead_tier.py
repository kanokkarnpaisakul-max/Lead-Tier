import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

# -----------------------------
# 1. สร้าง mock data 100,000 แถว + Tier + วันที่สร้าง Lead
# -----------------------------
np.random.seed(42)
num_rows = 100000

date_range = pd.date_range(start='2025-01-01', end='2025-09-25', freq='D')
dates = np.random.choice(date_range, size=num_rows)

data = {
    "Lead_ID": range(1, num_rows + 1),
    "อายุรถ(ปี)": np.random.randint(1, 11, size=num_rows),
    "อาชีพ": np.random.choice([
        "พนักงานบริษัทใหญ่", "ค้าขาย", "ฟรีแลนซ์", 
        "พนักงานบริษัทเล็ก", "นักศึกษา", "พนักงานรัฐ", "ธุรกิจส่วนตัว"
    ], size=num_rows),
    "ภูมิภาค": np.random.choice([
        "กรุงเทพ", "ภาคเหนือ", "ภาคกลาง", "ภาคใต้", 
        "ภาคตะวันออก", "ภาคตะวันออกเฉียงเหนือ"
    ], size=num_rows),
    "คะแนนเครดิต": np.random.randint(1, 6, size=num_rows),
    "วันที่สร้าง Lead": dates
}

df = pd.DataFrame(data)

# -----------------------------
# 1.1 สร้าง Tier แบบง่าย
# -----------------------------
def assign_tier(score):
    if score >= 5:
        return "Tier A"
    elif score >= 3:
        return "Tier B"
    else:
        return "Tier C"

df["Tier"] = df["คะแนนเครดิต"].apply(assign_tier)

# -----------------------------
# 2. ตั้งค่า Theme ผ่าน CSS
# -----------------------------
st.markdown("""
    <style>
    .reportview-container {
        background-color: #f5f5f5;
        color: #111111;
        font-family: "Arial", "Helvetica", sans-serif;
    }
    .stButton>button {
        background-color: #1f77b4;
        color: white;
        border-radius: 8px;
    }
    .stDownloadButton>button {
        background-color: #2ca02c;
        color: white;
        border-radius: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------------
# 3. ชื่อ Dashboard
# -----------------------------
st.title("Lead Tier Board")

# -----------------------------
# 4. Multi-select dropdown
# -----------------------------
job_options = df["อาชีพ"].unique().tolist()
selected_jobs = st.multiselect("เลือกอาชีพ", job_options, default=job_options)

region_options = df[df["อาชีพ"].isin(selected_jobs)]["ภูมิภาค"].unique().tolist()
selected_regions = st.multiselect("เลือกภูมิภาค", region_options, default=region_options)

age_options = df[
    (df["อาชีพ"].isin(selected_jobs)) & (df["ภูมิภาค"].isin(selected_regions))
]["อายุรถ(ปี)"].sort_values().unique().tolist()
selected_ages = st.multiselect("เลือกอายุรถ (ปี)", age_options, default=age_options)

# -----------------------------
# 5. Filter ข้อมูล
# -----------------------------
filtered_df = df[
    (df["อาชีพ"].isin(selected_jobs)) &
    (df["ภูมิภาค"].isin(selected_regions)) &
    (df["อายุรถ(ปี)"].isin(selected_ages))
]

st.write(f"จำนวน Lead ที่ตรงกับเงื่อนไข: {len(filtered_df)}")
st.dataframe(filtered_df.head(100))

# -----------------------------
# 6. KPI / % Conversion แบบ Card
# -----------------------------
total_leads = len(filtered_df)
tier_a = len(filtered_df[filtered_df['Tier']=='Tier A'])
conversion_rate = tier_a / total_leads * 100 if total_leads > 0 else 0

col1, col2, col3 = st.columns(3)
col1.metric(label="Total Leads", value=f"{total_leads:,}")
col2.metric(label="Tier A Leads", value=f"{tier_a:,}")
col3.metric(label="Conversion % (Tier A)", value=f"{conversion_rate:.1f}%")

# -----------------------------
# 7. Pie chart สัดส่วน Lead ตาม Tier (%)
# -----------------------------
tier_count = filtered_df.groupby("Tier").size().reset_index(name="จำนวน Lead")
tier_count['percent'] = tier_count['จำนวน Lead'] / tier_count['จำนวน Lead'].sum() * 100 if total_leads > 0 else 0

chart_pie = alt.Chart(tier_count).mark_arc().encode(
    theta=alt.Theta(field="percent", type="quantitative"),
    color=alt.Color("Tier:N", scale=alt.Scale(range=['#1f77b4', '#ff7f0e', '#2ca02c'])),
    tooltip=['Tier', alt.Tooltip('percent', format='.1f')]
).properties(
    width=400,
    height=400,
    title="สัดส่วน Lead ตาม Tier (%)"
)

st.altair_chart(chart_pie)

# -----------------------------
# 8. กราฟจำนวน Lead ตามอาชีพ (Grouped by Tier)
# -----------------------------
grouped_count = filtered_df.groupby(["อาชีพ","Tier"]).size().reset_index(name="จำนวน Lead")

chart_grouped = alt.Chart(grouped_count).mark_bar().encode(
    x=alt.X('อาชีพ:N', title='อาชีพ', sort=None),
    y=alt.Y('จำนวน Lead:Q', title='จำนวน Lead'),
    color=alt.Color('Tier:N', scale=alt.Scale(range=['#1f77b4', '#ff7f0e', '#2ca02c'])),
    column='Tier:N',
    tooltip=['อาชีพ','Tier','จำนวน Lead']
).properties(
    width=100,
    height=300,
    title="จำนวน Lead ตามอาชีพ (Grouped by Tier)"
)

st.altair_chart(chart_grouped)

# -----------------------------
# 9. Heatmap อาชีพ × ภูมิภาค
# -----------------------------
heatmap_data = filtered_df.groupby(["อาชีพ","ภูมิภาค"]).size().reset_index(name="จำนวน Lead")
chart_heatmap = alt.Chart(heatmap_data).mark_rect().encode(
    x='อาชีพ',
    y='ภูมิภาค',
    color=alt.Color('จำนวน Lead', scale=alt.Scale(scheme='blues')),
    tooltip=['อาชีพ','ภูมิภาค','จำนวน Lead']
).properties(width=600, height=400, title="Heatmap: อาชีพ × ภูมิภาค")

st.altair_chart(chart_heatmap)

# -----------------------------
# 10. Trend chart จำนวน Lead ตามวัน (Line chart)
# -----------------------------
trend_data = filtered_df.groupby(['วันที่สร้าง Lead', 'Tier']).size().reset_index(name='จำนวน Lead')

chart_trend = alt.Chart(trend_data).mark_line(point=True).encode(
    x='วันที่สร้าง Lead:T',
    y='จำนวน Lead:Q',
    color='Tier:N',
    tooltip=['วันที่สร้าง Lead','Tier','จำนวน Lead']
).properties(title='Trend จำนวน Lead ตาม Tier', width=700, height=400)

st.altair_chart(chart_trend)

# -----------------------------
# 11. Export CSV
# -----------------------------
csv = filtered_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="ดาวน์โหลดข้อมูล filtered CSV",
    data=csv,
    file_name='filtered_leads.csv',
    mime='text/csv'
)
