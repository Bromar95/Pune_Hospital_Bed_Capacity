import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Pune Hospital Bed Capacity", page_icon="🏥", layout="wide")

DATA_FILE = "PMC Hospital Infrastructure.csv"
POP_2011 = 3_124_458          # Census of India 2011, Pune Municipal Corporation
POP_2026_EST = 4_706_000      # third-party projection (census2011.co.in), shown as a range only
FIELDS = {"footfall": "Monthly footfall", "doctors": "Doctors", "nurses": "Nurses", "midwives": "Midwives",
          "emergency_beds": "Emergency beds", "ambulances": "Ambulance count", "beds": "Total beds"}


# ---------------------------------------------------------------- data preparation (mirrors the notebook)
def facility_group(t):
    t = t.strip().lower()
    if t.startswith("dispensary"):                                return "Dispensary / OPD"
    if t.replace(" ", "") == "mat+gen":                           return "Maternity + General"
    if t in {"genral", "general", "gen", "hospital (general)"}:   return "General"
    if "maternity" in t:                                          return "Maternity"
    if t.startswith("opt") or "opth" in t:                        return "Ophthalmology"
    if t.startswith("ortho"):                                     return "Orthopaedic"
    if t in {"ent", "mat+ent"}:                                   return "ENT"
    if t in {"pediatric"}:                                        return "Paediatric"
    if t in {"aurvedic", "homeopathic"} or "ayurved" in t:        return "Ayurvedic / Homeopathic"
    if "infectious" in t:                                         return "Infectious Disease"
    return "Other Specialty"


@st.cache_data
def load_data():
    raw = pd.read_csv(DATA_FILE)
    raw.columns = raw.columns.str.strip()
    df = raw.copy()
    df.columns = ["city", "zone_name", "ward", "zone_no", "ward_no", "facility", "type_raw", "class_raw",
                  "pharmacy_raw", "emergency_beds", "beds", "doctors", "nurses", "midwives",
                  "footfall", "ambulance_raw", "ambulances"]
    df["ownership"] = df["class_raw"].str.strip().str.title()
    df["facility_type"] = df["type_raw"].apply(facility_group)
    df["ambulance_flag"] = df["ambulance_raw"].str.strip().str.upper()

    zone_from_name = pd.to_numeric(df["zone_name"], errors="coerce")
    name_to_zone = (df.dropna(subset=["zone_no", "zone_name"])
                      .assign(k=lambda d: d["zone_name"].str.strip().str.lower())
                      .groupby("k")["zone_no"].agg(lambda s: s.mode().iloc[0]))
    zone_lookup = df["zone_name"].str.strip().str.lower().map(name_to_zone)
    zone = df["zone_no"].fillna(zone_from_name).fillna(zone_lookup)
    df["zone"] = zone.map(lambda z: f"Zone {int(z)}" if pd.notna(z) else "Unassigned")

    daycare_name = df["facility"].str.contains(r"day[\s-]?care", case=False, regex=True)
    df["care_tier"] = np.select(
        [df["beds"] == 0, (df["beds"] <= 2) | daycare_name],
        ["Outpatient only", "Day-care / minimal beds"], default="Inpatient (3+ beds)")
    return df


def field_pattern(s):
    top_share = s.value_counts(normalize=True).iloc[0]
    runs = int((s != s.shift()).sum())
    if top_share == 1:
        return "Same value for every facility", top_share, runs
    if runs / len(s) < 0.02:
        return "Filled in long blocks", top_share, runs
    return "Varies by facility", top_share, runs


df = load_data()
public_inp = df[(df["ownership"] == "Public") & (df["care_tier"] == "Inpatient (3+ beds)")].copy()

# ---------------------------------------------------------------- header
st.title("🏥 Pune Hospital Bed Capacity and Data Reliability")
st.caption("737 healthcare facilities in the Pune Municipal Corporation (PMC) area. Built from the PMC hospital "
           "infrastructure dataset, which has no collection date. For learning purposes only.")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Facilities", f"{len(df):,}")
k2.metric("Total beds", f"{df['beds'].sum():,}")
k3.metric("Private share of beds", f"{df.loc[df['ownership'] == 'Private', 'beds'].sum() / df['beds'].sum():.1%}")
k4.metric("Footfall values that are the 2,550 placeholder", f"{(df['footfall'] == 2550).mean():.0%}")

tab_cap, tab_rel, tab_occ = st.tabs(["🛏️ Capacity", "🔍 Data reliability", "📈 Occupancy"])

# ---------------------------------------------------------------- capacity tab
with tab_cap:
    st.subheader("Where are the beds?")
    f1, f2, f3, f4 = st.columns(4)
    zones = f1.multiselect("Zone", sorted(df["zone"].unique()), default=sorted(df["zone"].unique()))
    types = f2.multiselect("Facility type", sorted(df["facility_type"].unique()), default=sorted(df["facility_type"].unique()))
    owners = f3.multiselect("Ownership", ["Private", "Public"], default=["Private", "Public"])
    tiers = f4.multiselect("Care tier", ["Inpatient (3+ beds)", "Day-care / minimal beds", "Outpatient only"],
                           default=["Inpatient (3+ beds)", "Day-care / minimal beds", "Outpatient only"])
    sel = df[df["zone"].isin(zones) & df["facility_type"].isin(types) & df["ownership"].isin(owners) & df["care_tier"].isin(tiers)]

    if sel.empty:
        st.warning("No facilities match these filters.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Facilities", f"{len(sel):,}")
        c2.metric("Beds", f"{sel['beds'].sum():,}")
        inpatient_sel = sel[sel["care_tier"] == "Inpatient (3+ beds)"]
        c3.metric("Median beds (inpatient sites)", f"{inpatient_sel['beds'].median():.0f}" if len(inpatient_sel) else "n/a")
        top10 = sel.nlargest(10, "beds")["beds"].sum() / max(sel["beds"].sum(), 1)
        c4.metric("Share of beds in 10 largest sites", f"{top10:.0%}")

        left, right = st.columns(2)
        by_zone = sel.groupby(["zone", "ownership"], as_index=False)["beds"].sum()
        fig = px.bar(by_zone, x="zone", y="beds", color="ownership", title="Beds by zone and ownership",
                     color_discrete_map={"Private": "#4C72B0", "Public": "#DD8452"})
        fig.update_layout(xaxis_title="", yaxis_title="Beds", legend_title="")
        left.plotly_chart(fig)

        by_type = sel.groupby("facility_type", as_index=False).agg(beds=("beds", "sum"), facilities=("facility", "count"))
        fig = px.bar(by_type.sort_values("beds"), x="beds", y="facility_type", orientation="h",
                     hover_data=["facilities"], title="Beds by facility type", color_discrete_sequence=["#55A868"])
        fig.update_layout(xaxis_title="Beds", yaxis_title="")
        right.plotly_chart(fig)

        st.markdown("**Beds per 1,000 people (whole PMC area, true inpatient beds)**")
        all_inp = df.loc[df["care_tier"] == "Inpatient (3+ beds)", "beds"].sum()
        pub_beds = public_inp["beds"].sum()
        b1, b2, b3 = st.columns(3)
        b1.metric("All inpatient beds per 1,000", f"{all_inp / POP_2011 * 1000:.2f}",
                  help=f"{all_inp / POP_2026_EST * 1000:.2f} using a 2026 population estimate")
        b2.metric("Public inpatient beds per 1,000", f"{pub_beds / POP_2011 * 1000:.2f}",
                  help=f"{pub_beds / POP_2026_EST * 1000:.2f} using a 2026 population estimate")
        b3.metric("IPHS 2022 minimum / NHP 2017 target", "1.0 / 2.0")
        st.caption("Population: Census of India 2011 (3,124,458). Norms: Indian Public Health Standards 2022 and "
                   "National Health Policy 2017. Pune's hospitals also serve patients from outside the city, so "
                   "per-capita figures overstate beds available per resident.")

        st.markdown("**Facility list**")
        cols = ["facility", "zone", "facility_type", "ownership", "care_tier", "beds"]
        st.dataframe(sel[cols].sort_values("beds", ascending=False), hide_index=True)
        st.download_button("Download filtered list (CSV)", sel[cols].to_csv(index=False), "pmc_facilities_filtered.csv")

# ---------------------------------------------------------------- data reliability tab
with tab_rel:
    st.subheader("Which fields can be trusted, and for which facilities?")
    st.write("A field where every facility reports the same value, or where values change only in long blocks "
             "in file order, was filled in at source rather than measured.")

    rows = []
    for col, label in FIELDS.items():
        for own, grp in df.groupby("ownership"):
            pattern, top_share, runs = field_pattern(grp[col])
            rows.append({"Field": label, "Ownership": own, "Pattern": pattern,
                         "Most common value": grp[col].mode().iloc[0],
                         "Share with that value": f"{top_share:.0%}", "Value changes in file order": runs})
    score = pd.DataFrame(rows)
    grid = score.pivot(index="Field", columns="Ownership", values="Pattern").loc[list(FIELDS.values())]
    code = {"Varies by facility": 0, "Filled in long blocks": 1, "Same value for every facility": 2}
    fig = go.Figure(go.Heatmap(z=grid.apply(lambda c: c.map(code)).values, x=grid.columns, y=grid.index,
                               text=grid.values, texttemplate="%{text}", zmin=0, zmax=2, showscale=False,
                               colorscale=[[0, "#55A868"], [0.5, "#F0B648"], [1, "#C44E52"]], xgap=3, ygap=3))
    fig.update_layout(title="Data reliability scorecard", height=430, yaxis_autorange="reversed")
    st.plotly_chart(fig)

    r1, r2, r3 = st.columns(3)
    r1.metric("Private facilities reporting 2,550 patients/month", f"{(df.loc[df['ownership'] == 'Private', 'footfall'] == 2550).sum()} of 663")
    contra = df["ambulance_flag"].isin(["N.A.", "NO"]) & (df["ambulances"] > 0)
    r2.metric("Ambulance service 'No/N.A.' but count > 0", f"{contra.sum()}")
    r3.metric("Public facilities with 0 emergency beds", f"{(df.loc[df['ownership'] == 'Public', 'emergency_beds'] == 0).sum()} of 74")

    left, right = st.columns(2)
    fig = px.histogram(df, x="footfall", color="ownership", nbins=60, log_y=True,
                       title="Monthly footfall: one spike at 2,550", color_discrete_map={"Private": "#4C72B0", "Public": "#DD8452"})
    fig.update_layout(xaxis_title="Average monthly patient footfall", yaxis_title="Facilities (log scale)", legend_title="")
    left.plotly_chart(fig)

    priv = df[df["ownership"] == "Private"].reset_index(drop=True)
    fig = px.scatter(priv, x=priv.index, y="emergency_beds", title="Private emergency beds, in file order",
                     hover_data=["facility", "beds"], color_discrete_sequence=["#F0B648"])
    fig.update_layout(xaxis_title="Row position in the source file", yaxis_title="Emergency beds")
    right.plotly_chart(fig)
    st.caption("Private emergency bed counts change only 7 times across 663 rows, the pattern of a block fill-down. "
               "68 private facilities list more emergency beds than total beds.")

    with st.expander("Full scorecard table"):
        st.dataframe(score, hide_index=True)

# ---------------------------------------------------------------- occupancy tab
with tab_occ:
    st.subheader("Estimated occupancy and bed pressure (20 public inpatient facilities)")
    st.info("Only public facilities report real footfall. Footfall counts all visits, including outpatients, so "
            "these estimates rank relative pressure. They are not measured occupancy rates.")

    s1, s2, s3 = st.columns(3)
    admit = s1.slider("Share of monthly patients admitted (%)", 1, 20, 5) / 100
    alos = s2.slider("Average length of stay (days)", 1, 7, 3)
    target = s3.slider("Occupancy threshold (%)", 70, 95, 85) / 100

    occ = public_inp[["facility", "facility_type", "beds", "footfall", "nurses"]].copy()
    occ["label"] = occ["facility"].str.replace(r"Late |Maternity Home,? ?", "", regex=True).str[:38]
    occ["est_occupancy_%"] = (occ["footfall"] * admit * alos / (occ["beds"] * 30) * 100).round(0)
    occ["admission_share_needed_%"] = (target * occ["beds"] * 30 / (occ["footfall"] * alos) * 100).round(1)
    occ["beds_per_nurse"] = (occ["beds"] / occ["nurses"].replace(0, np.nan)).round(1)
    over = (occ["est_occupancy_%"] >= target * 100).sum()

    m1, m2, m3 = st.columns(3)
    m1.metric(f"Facilities at or above {target:.0%}", f"{over} of {len(occ)}")
    m2.metric("Median estimated occupancy", f"{occ['est_occupancy_%'].median():.0f}%")
    m3.metric("Cannot reach the threshold even if all patients are admitted", f"{(occ['admission_share_needed_%'] > 100).sum()}")

    left, right = st.columns(2)
    o = occ.sort_values("est_occupancy_%")
    fig = px.bar(o, x="est_occupancy_%", y="label", orientation="h", hover_data=["beds", "footfall"],
                 color=np.where(o["est_occupancy_%"] >= target * 100, "At or above threshold", "Below threshold"),
                 color_discrete_map={"At or above threshold": "#C44E52", "Below threshold": "#4C72B0"},
                 title=f"Estimated occupancy: {admit:.0%} admitted, {alos}-day stay")
    fig.add_vline(x=target * 100, line_dash="dash", line_color="black")
    fig.update_layout(xaxis_title="Estimated occupancy (%)", yaxis_title="", legend_title="", height=620)
    left.plotly_chart(fig)

    b = occ.sort_values("admission_share_needed_%", ascending=False)
    fig = px.bar(b, x="admission_share_needed_%", y="label", orientation="h", log_x=True,
                 hover_data=["beds", "footfall"], color_discrete_sequence=["#55A868"],
                 title=f"Break-even: admission share needed to reach {target:.0%} ({alos}-day stay)")
    fig.add_vline(x=admit * 100, line_dash="dash", line_color="#C44E52",
                  annotation_text=f"Your assumption: {admit:.0%}", annotation_position="top")
    fig.update_layout(xaxis_title="Admission share needed (%, log scale, lower = more pressure)", yaxis_title="", height=620)
    right.plotly_chart(fig)

    st.markdown("**Ranking: lowest admission share needed = highest bed pressure**")
    st.dataframe(occ.sort_values("admission_share_needed_%")[
        ["facility", "beds", "footfall", "admission_share_needed_%", "est_occupancy_%", "beds_per_nurse"]], hide_index=True)
    st.caption("Formula: estimated occupancy = monthly footfall x admission share x length of stay / (beds x 30). "
               "Break-even share = threshold x beds x 30 / (footfall x length of stay).")

st.divider()
st.caption("Data: Pune Municipal Corporation hospital infrastructure dataset. Analysis and code: "
           "[github.com/Bromar95](https://github.com/Bromar95)")
