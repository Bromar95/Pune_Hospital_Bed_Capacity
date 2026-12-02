# 🏥 Pune Hospital Bed Capacity: Data Reliability and Occupancy Analysis

🚀 **Live App:** [pune-hospital-bed-capacity.streamlit.app](https://pune-hospital-bed-capacity.streamlit.app/)

## 📌 Project Overview

This project is an exploratory data analysis (EDA) of hospital bed capacity across 737 healthcare facilities in Pune, India, built in Python and deployed as an interactive Streamlit dashboard. It uses the Pune Municipal Corporation (PMC) hospital infrastructure dataset, which lists each facility's zone, type, ownership, total and emergency beds, doctors, nurses, midwives, average monthly patient footfall, pharmacy, and ambulance service.

The base analysis audits the data, maps where the beds are by facility type, ownership, and zone, and estimates bed occupancy under stated assumptions. I then expanded it to ask the question every occupancy figure depends on: **can these inputs be trusted?** I added a data reliability scorecard, a break-even occupancy ranking that does not require guessing an admission rate, a separation of day-care sites from true inpatient facilities, a sourced beds-per-1,000 benchmark, a corrected staffing analysis, a capacity review shortlist, ready-to-run occupancy functions, and a draft data dictionary. The audit found that **all 663 private facilities report exactly 2,550 patients a month, 2 doctors, 2 nurses, and 3 midwives**, so occupancy and staffing can only be analysed for the 74 public facilities. It also found that **an earlier staffing finding was an artifact of those placeholders**, and corrected it.

## 🎯 Key Features

✅ **Data Reliability Scorecard:** Rates every numeric field by ownership as varying by facility, filled in long blocks, or the same value for every facility.
✅ **Capacity Analysis:** Beds by facility type, ownership, and zone, with concentration in the largest facilities.
✅ **Day-care Separation:** Splits facilities into outpatient only, day-care or minimal beds, and true inpatient (3+ beds).
✅ **Outside-in Benchmark:** Inpatient beds per 1,000 people compared with national figures and Indian planning norms, with sources.
✅ **Occupancy Sensitivity:** Estimated occupancy under different admission shares and lengths of stay.
✅ **Break-even Occupancy:** Ranks public facilities by the admission share needed to reach 85% occupancy, without assuming an admission rate.
✅ **Corrected Staffing Analysis:** Beds per nurse and per doctor using only facilities with real staff counts.
✅ **Capacity Review Shortlist:** Flags public facilities for bed pressure, thin nursing, or data checks.
✅ **Ready for Real Data:** Functions for true Bed Occupancy Rate, Average Length of Stay, and bed turnover, a submission check, and a data request template.
✅ **Draft Data Dictionary:** Working definitions, reliability ratings, and 17 questions for PMC, starting with the collection date.
✅ **Streamlit Dashboard:** Capacity tab with filters, data reliability tab, and occupancy tab with adjustable assumptions.

## 📂 Repository Files

| File | Description |
|:---|:---|
| `Hospital_Bed_Occupancy.ipynb` | Jupyter Notebook with the full analysis and outputs |
| `app.py` | Streamlit dashboard with capacity, data reliability, and occupancy tabs |
| `PMC Hospital Infrastructure.csv` | Raw dataset: 737 rows and 17 columns |
| `requirements.txt` | Packages used to deploy the app |
| `data_request_template.csv` | What each facility needs to submit, in priority order |
| `data_dictionary_draft.csv` | Draft data dictionary with reliability ratings and questions for PMC |
| `*.png` | Charts saved from the notebook |

## 🧹 Data Preparation

- Loaded the data with `pd.read_csv()` using a relative file path, so the notebook and app run on any computer and on Streamlit Cloud.
- Stripped stray spaces from column headers and renamed all 17 columns to short, clear names.
- Dropped `Ward No.` (100% empty) and `City Name` (a single value).
- Collapsed 43 spellings of facility type (for example `GENRAL`, `GEN`, and `General`) into 11 groups.
- Reconciled the zone fields. Private rows store the zone number in the zone name column, so zones were recovered from both columns. 38 public sites remain unassigned.
- Flagged 54 zero-bed facilities as outpatient only and 80 sites with 1 to 2 beds, or "day-care" in the name, as day-care or minimal-bed sites.
- **Flagged a clinical plausibility issue.** 90% of facilities report exactly 2,550 patients a month. Real monthly footfall would not be identical across hundreds of hospitals of very different sizes, so this is a placeholder, not an observation.

## 🛠️ Skills & Tools Applied

- **Language and Environment:** Python, Visual Studio Code, Jupyter Notebook
- **Libraries:** pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit
- **Analysis:** Data auditing, field reliability scoring, grouping and aggregation, sensitivity analysis, break-even analysis, Spearman correlation
- **Visualization:** Heatmaps, bar and stacked bar charts, scatter plots, histograms, log-scale charts
- **App Development:** Tabs, multiselect filters, sliders, KPI metrics, data caching, CSV download
- **Deployment:** GitHub and Streamlit Community Cloud
- **Health Systems Knowledge:** Bed Occupancy Rate, Average Length of Stay, bed turnover, the 85% occupancy threshold, Indian Public Health Standards bed norms

## 📈 Business Questions Answered

This project provides insights into:

- Can the occupancy inputs in this dataset be trusted, and for which facilities?
- Where are the beds, and who owns them?
- How does bed supply compare with national figures and planning norms?
- Which public facilities are under the most bed pressure?
- Is staffing keeping pace with bed capacity?
- What data would be needed to measure occupancy properly?

## 💡 Key Insights

### Data Reliability

![Data reliability scorecard](reliability_scorecard.png)

- **Occupancy cannot be computed reliably from this dataset as supplied.** All 663 private facilities (90% of the total) report exactly 2,550 patients a month, and footfall counts visits rather than bed-days.
- **Most private fields are placeholders, not only footfall.** 5 of 7 numeric fields hold a single value for every private facility: footfall (2,550), doctors (2), nurses (2), midwives (3), and ambulances (1). Total beds is the only field that varies for both private and public facilities.
- **Private emergency beds were filled in blocks.** The value changes only 7 times across 663 rows in file order, which explains why 68 private facilities list more emergency beds than total beds.
- **Public data has gaps too.** All 74 public facilities report 0 emergency beds, including Kamla Nehru Hospital (450 beds). 623 facilities (617 private, 6 public) list ambulance service as "No" or "N.A." while reporting at least one ambulance.

### Bed Capacity

- **Capacity is concentrated and mostly private.** Private facilities hold 92.8% of all 16,009 beds across 663 sites. Public facilities hold 7.2% across 74 sites, most of them zero-bed dispensaries.
- **The 10 largest facilities hold 29% of all beds**, while the typical facility is small.

![Care tiers](care_tiers.png)

- **Day-care sites blur the picture.** 80 facilities (10.9% of sites), half of them eye clinics, are day-care or minimal-bed sites holding only 1.0% of beds. Separating them raises the typical inpatient facility from 8 to 10 beds and changes zone comparisons: Zone 3 rises from 6 to 8 beds and Zone 2 from 7 to 9.

![Beds per 1,000 benchmark](beds_per_1000_benchmark.png)

| Basis | Beds | Per 1,000 (2011 Census) | Per 1,000 (2026 estimate) |
|:---|---:|---:|---:|
| All inpatient beds | 15,855 | 5.07 | 3.37 |
| Public inpatient beds only | 1,156 | 0.37 | 0.25 |

- **Total beds look plentiful, but public beds fall short.** All inpatient beds exceed the National Health Policy 2017 target of 2 per 1,000. Public beds alone fall below the Indian Public Health Standards (IPHS 2022) minimum of 1 per 1,000. Because Pune's hospitals also serve patients from outside the city, these figures overstate beds available per resident.

### Occupancy and Bed Pressure (20 public inpatient facilities)

- **Estimated occupancy depends almost entirely on assumptions.** Across admission shares of 2% to 10% and stays of 2 to 5 days, median estimated occupancy ranges from 20% to 253%.

![Break-even occupancy](break_even_occupancy.png)

- **Break-even analysis ranks bed pressure without guessing an admission rate.** 3 of 20 public facilities would pass 85% occupancy if just 2% of their monthly patients were admitted for 3 days, 10 would pass at 5%, and 13 at 10%. All of the highest-pressure sites are small maternity homes, while the large hospitals rank lowest.
- **One facility's figures need checking.** Rajmata Jijau Mitra Mandal could not reach 85% even if every patient were admitted.

![Capacity review shortlist](capacity_review_shortlist.png)

- **Bed pressure and staffing pressure never overlap.** Ten small maternity homes (8 to 20 beds) show bed pressure but are well staffed (1.3 to 6.7 beds per nurse), so they need more beds. Four facilities, including Dr. Naidu Infectious Disease Hospital (28.6 beds per nurse), show thin nursing despite low visit loads, so they need more nurses.

### Staffing (Corrected)

![Corrected staffing](staffing_corrected.png)

| Bed band | Original beds per nurse | Public facilities only |
|:---|---:|---:|
| 3-10 | 2.5 | 2.5 |
| 11-30 | 7.5 | 5.3 |
| 31-100 | 24.8 | 7.2 |
| 100+ | 61.5 | 10.0 |

- **The original staffing finding was an artifact.** Every private facility reports 2 nurses, so beds per nurse rose with bed count by construction. Using only the 20 public inpatient facilities with real staff counts, the largest facilities have 10.0 beds per nurse, not 61.5.
- **Real staffing grows with size.** Among public facilities, beds and doctors correlate at ρ = 0.67 and beds and nurses at ρ = 0.37, compared with 0.10 and 0.12 when placeholder rows were included.

*Note: Footfall counts all visits, including outpatients, so pressure rankings show relative load and overstate inpatient demand. The dataset has no collection date. The findings demonstrate data auditing and capacity review methods, not measured occupancy.*

## 📋 Recommendations

1. **Collect inpatient bed-days, admissions, and discharges (or a daily census)** to compute true Bed Occupancy Rate, Average Length of Stay, and bed turnover. The functions in the notebook are ready to run on this data.
2. **Replace placeholder values, starting with the 583 private inpatient facilities.** They hold 91.8% of all beds, so their data would unlock occupancy analysis for almost the entire network.
3. **Add a reporting month to every submission** to enable monthly and seasonal trends.
4. **Prioritise a bed-capacity review of the 10 high-pressure public maternity homes**, after splitting footfall into admissions and outpatient visits.
5. **Review nursing levels at the 4 thin-nursing public facilities** and validate staffing against rosters.
6. **Ask PMC for a data dictionary and a collection date**, using the 17 questions in `data_dictionary_draft.csv`.

## 🚀 Learning Outcomes

Building this project strengthened my skills in:

📌 Checking whether data can be trusted before building metrics on it<br>
📌 Detecting placeholder and block-filled values with simple, repeatable tests<br>
📌 Reframing a sensitivity analysis as a break-even question<br>
📌 Benchmarking local results against national norms with cited sources<br>
📌 Catching and correcting my own earlier finding when the data behind it failed<br>
📌 Turning data gaps into a concrete data request and dictionary<br>
📌 Building and deploying an interactive Streamlit dashboard for a non-technical audience<br>

## 🔮 Next Steps

- Apply the occupancy functions to real monthly bed-day and admission data once collected.
- Map facilities and beds by ward to find areas with few nearby inpatient beds.
- Add patient travel patterns to adjust beds per 1,000 for patients from outside the city.
- Repeat the reliability scorecard on other city health datasets to test how common placeholder values are.

## 📚 Sources

- Population: [Census of India 2011, Pune Municipal Corporation (via census2011.co.in)](https://www.census2011.co.in/data/town/802814-pune-maharashtra.html)
- Bed norms: [Lok Sabha Unstarred Question No. 4360, Ministry of Health and Family Welfare (2024)](https://eparlib.sansad.in/bitstream/123456789/2987466/1/AU4360_wkfa0t.pdf)
- National beds per 1,000: [PRS Legislative Research, Demand for Grants 2024-25 Analysis: Health and Family Welfare](https://prsindia.org/budgets/parliament/demand-for-grants-2024-25-analysis-health-and-family-welfare)

## 🙌 Acknowledgment

This project taught me that the most important question in an analysis is often whether the data deserves to be analysed. Checking which fields were real, and for which facilities, changed what could be concluded about occupancy, corrected a staffing finding I had already made, and turned the gaps into a clear request for better data.

## 👨‍💻 Author

**Omar Shazley**: Data Analyst | Python, Excel, SQL, and healthcare data analytics

💼 [LinkedIn](https://www.linkedin.com/in/omar-shazley-914a16b1/)<br>
💻 [GitHub Portfolio](https://github.com/Bromar95)<br>
📧 Email: [omarshazley@gmail.com](mailto:omarshazley@gmail.com)

✨ If you like this project, don't forget to ⭐ star the repo!
