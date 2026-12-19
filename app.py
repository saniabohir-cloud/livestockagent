"""
Crop + Livestock Management Agent (AgriMind add-on for hackathon)
Simple Urdu / English. No API key needed - rule-based agent advice.
Run: streamlit run app.py
"""
from datetime import date

try:
    import streamlit as st
except ImportError:  # allows logic testing without streamlit installed
    st = None


# ---------------- Pure logic (tested) ----------------
def crop_profit(harvest_kg, acres, price_per_kg, total_cost):
    acres = float(acres or 0)
    harvest_kg = float(harvest_kg or 0)
    revenue = harvest_kg * float(price_per_kg or 0)
    profit = revenue - float(total_cost or 0)
    yield_per_acre = harvest_kg / acres if acres > 0 else 0
    profit_per_acre = profit / acres if acres > 0 else 0
    return {
        "revenue": round(revenue, 2),
        "profit": round(profit, 2),
        "yield_per_acre_kg": round(yield_per_acre, 2),
        "profit_per_acre": round(profit_per_acre, 2),
    }


def livestock_profit(milk_litres_day, milk_price, days, feed_cost, other_cost, sale_income=0):
    milk_income = float(milk_litres_day or 0) * float(milk_price or 0) * float(days or 0)
    total_cost = float(feed_cost or 0) + float(other_cost or 0)
    profit = milk_income + float(sale_income or 0) - total_cost
    return {
        "milk_income": round(milk_income, 2),
        "total_cost": round(total_cost, 2),
        "profit": round(profit, 2),
    }


def crop_advice(disease_note="", irrigation="", profit=0):
    tips = []
    d = (disease_note or "").lower()
    if any(w in d for w in ["rust", "kangi", "yellow", "peela", "spot", "dhabba"]):
        tips.append("Disease note mila / Disease found: pehle photo se confirm karein, foran spray na karein. / Confirm with a photo first, do not spray immediately.")
    if "rain" in (irrigation or "").lower() or "barish" in (irrigation or "").lower():
        tips.append("Barish qareeb hai to spray/irrigation wait karein. / Rain expected: wait before spray or irrigation.")
    if profit < 0:
        tips.append("Profit negative hai: khaad/seed cost aur mandi price dobara check karein. / Profit is negative: re-check input cost and mandi price.")
    if not tips:
        tips.append("Record theek hai. Har hafta inspection aur pani ka record likhein. / Record looks fine. Write inspection and water record every week.")
    return tips


# Fake / demo example only - not real companies, farms, people or land records.
FAKE_FARM_STRUCTURE = [
    {
        "Company / Business Unit": "Green Farms (fake)",
        "Farm": "Multan Farm",
        "Location": "Multan",
        "GPS Latitude": 30.1,
        "GPS Longitude": 71.4,
        "GPS Boundary": "Fake boundary: 30.100,71.400 to 30.105,71.405",
        "Field": "Field A",
        "Block": "Block 1",
        "Plot": "Plot 1",
        "Acres": 5.0,
        "Ownership": "Lease",
        "Lease Record": "Fake lease, ends 2027-12-31, rent PKR 100,000/year",
        "Manager": "Ali (fake)",
        "Budget PKR": 500000,
    },
    {
        "Company / Business Unit": "Green Farms (fake)",
        "Farm": "Sahiwal Farm",
        "Location": "Sahiwal",
        "GPS Latitude": 30.7,
        "GPS Longitude": 73.1,
        "GPS Boundary": "Fake boundary: 30.700,73.100 to 30.706,73.107",
        "Field": "Field B",
        "Block": "Block 2",
        "Plot": "Plot 3",
        "Acres": 8.0,
        "Ownership": "Owned",
        "Lease Record": "Not leased - fake owned land",
        "Manager": "Fatima (fake)",
        "Budget PKR": 750000,
    },
    {
        "Company / Business Unit": "Agri Unit North (fake)",
        "Farm": "Faisalabad Farm",
        "Location": "Faisalabad",
        "GPS Latitude": 31.4,
        "GPS Longitude": 73.1,
        "GPS Boundary": "Fake boundary: 31.400,73.100 to 31.404,73.106",
        "Field": "Field C",
        "Block": "Block 1",
        "Plot": "Plot 2",
        "Acres": 6.0,
        "Ownership": "Lease",
        "Lease Record": "Fake lease, ends 2028-06-30, rent PKR 120,000/year",
        "Manager": "Usman (fake)",
        "Budget PKR": 600000,
    },
]


def farm_structure_summary(records):
    """Summarise company -> farm -> field/block/plot records."""
    records = records or []
    companies = {r.get("Company / Business Unit") for r in records if r.get("Company / Business Unit")}
    farms = {
        (r.get("Company / Business Unit"), r.get("Farm"))
        for r in records if r.get("Farm")
    }
    return {
        "companies": len(companies),
        "farms": len(farms),
        "plots": len(records),
        "total_acres": round(sum(float(r.get("Acres") or 0) for r in records), 2),
        "total_budget_pkr": round(sum(float(r.get("Budget PKR") or 0) for r in records), 2),
        "lease_count": sum(1 for r in records if str(r.get("Ownership", "")).lower() == "lease"),
        "owned_count": sum(1 for r in records if str(r.get("Ownership", "")).lower() == "owned"),
    }


def livestock_advice(vaccination="", milk_litres_day=0, medical=""):
    tips = []
    v = (vaccination or "").lower()
    if not v or "pending" in v or "due" in v or "nahi" in v:
        tips.append("Vaccination pending/due hai: date fix karein, record me likhein. / Vaccination pending/due: fix a date and record it.")
    if float(milk_litres_day or 0) > 0 and float(milk_litres_day) < 3:
        tips.append("Doodh kam hai: feed, pani aur health check karein. / Milk is low: check feed, water and health.")
    if medical:
        tips.append("Medical note hai: dawa ki date aur dose record rakhein, doctor se confirm karein. / Medical note present: record medicine date/dose, confirm with a vet.")
    if not tips:
        tips.append("Record theek hai. Roz doodh aur feed likhein. / Record looks fine. Write milk and feed daily.")
    return tips


# ---------------- UI ----------------
def main():
    st.set_page_config(page_title="Crop + Livestock Agent", page_icon="🌾", layout="wide")
    lang = st.sidebar.radio("Language / Zaban", ["English", "Urdu (Roman)"])
    ur = lang.startswith("Urdu")

    def t(en, roman):
        return roman if ur else en

    st.title("🌾 " + t("Crop + Livestock Management Agent", "Fasal + Janwar Management Agent"))
    st.caption(t("Add records, see yield/profit and milk/vaccination. Simple, no login.",
                 "Record add karein, yield/profit aur doodh/vaccination dekhein. Simple, login nahi."))

    if "farms" not in st.session_state:
        st.session_state.farms = [dict(r) for r in FAKE_FARM_STRUCTURE]
    if "crops" not in st.session_state:
        st.session_state.crops = []
    if "animals" not in st.session_state:
        st.session_state.animals = []

    tab0, tab1, tab2, tab3 = st.tabs([
        "🏢 " + t("Farm Structure", "Farm Structure"),
        "🌱 " + t("Crop Management", "Fasal Management"),
        "🐄 " + t("Livestock Management", "Janwar Management"),
        "🤖 " + t("Agent Advice", "Agent Mashwara"),
    ])

    # ---- Farm structure (fake example) ----
    with tab0:
        st.subheader(t("Company → Farm → Field / Block / Plot",
                       "Company → Farm → Field / Block / Plot"))
        st.caption(t("Fake demo example only: companies, farms, GPS, lease, managers and budgets are not real.",
                     "Sirf fake demo example hai: companies, farms, GPS, lease, managers aur budgets asal nahi hain."))
        with st.form("farm_form"):
            c1, c2, c3 = st.columns(3)
            company = c1.text_input(t("Company / business unit", "Company / business unit"), "Green Farms (fake)")
            farm = c2.text_input(t("Farm", "Farm"), "Multan Farm")
            location = c3.text_input(t("Farm location", "Farm location"), "Multan")
            gps_lat = c1.number_input(t("GPS latitude", "GPS latitude"), value=30.1, format="%.4f")
            gps_lon = c2.number_input(t("GPS longitude", "GPS longitude"), value=71.4, format="%.4f")
            gps_boundary = c3.text_input(t("GPS boundary", "GPS boundary"),
                                         "Fake boundary: 30.100,71.400 to 30.105,71.405")
            field_name = c1.text_input(t("Field", "Field"), "Field A")
            block = c2.text_input(t("Block", "Block"), "Block 1")
            plot = c3.text_input(t("Plot", "Plot"), "Plot 1")
            farm_acres = c1.number_input(t("Acres", "Acre"), min_value=0.0, value=5.0, step=0.5)
            ownership = c2.selectbox(t("Land ownership", "Zameen ownership"),
                                     ["Lease", "Owned", "Shared / family", "Other"])
            manager = c3.text_input(t("Farm manager", "Farm manager"), "Ali (fake)")
            lease_record = c1.text_input(t("Lease record", "Lease record"),
                                         "Fake lease, ends 2027-12-31, rent PKR 100,000/year")
            budget = c2.number_input(t("Farm budget (PKR)", "Farm budget (PKR)"),
                                     min_value=0.0, value=500000.0, step=10000.0)
            if st.form_submit_button(t("Add farm structure record", "Farm structure record add karein")):
                st.session_state.farms.append({
                    "Company / Business Unit": company, "Farm": farm, "Location": location,
                    "GPS Latitude": gps_lat, "GPS Longitude": gps_lon,
                    "GPS Boundary": gps_boundary, "Field": field_name, "Block": block,
                    "Plot": plot, "Acres": farm_acres, "Ownership": ownership,
                    "Lease Record": lease_record, "Manager": manager, "Budget PKR": budget,
                })
                st.success(t("Farm structure record added.", "Farm structure record add ho gaya."))
        if st.session_state.farms:
            st.dataframe(st.session_state.farms, use_container_width=True)
            summary = farm_structure_summary(st.session_state.farms)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric(t("Companies", "Companies"), summary["companies"])
            m2.metric(t("Farms", "Farms"), summary["farms"])
            m3.metric(t("Total acres", "Total acre"), f"{summary['total_acres']:,.1f}")
            m4.metric(t("Total budget (PKR)", "Total budget (PKR)"),
                      f"{summary['total_budget_pkr']:,.0f}")
            st.write(t(f"Lease plots: {summary['lease_count']} | Owned plots: {summary['owned_count']}",
                       f"Lease plots: {summary['lease_count']} | Owned plots: {summary['owned_count']}"))

    # ---- Crop ----
    with tab1:
        with st.form("crop_form"):
            c1, c2, c3 = st.columns(3)
            crop = c1.text_input(t("Crop (e.g. Wheat)", "Fasal (maslan Gandum)"), "Wheat")
            variety = c2.text_input(t("Variety", "Variety / Qisam"))
            season = c3.selectbox(t("Season", "Mausam"), ["Rabi", "Kharif", "Other"])
            field = c1.text_input(t("Field name/number", "Khet ka naam/number"))
            acres = c2.number_input(t("Acres", "Acre"), min_value=0.0, value=1.0, step=0.5)
            rotation = c3.text_input(t("Crop rotation (last crop)", "Rotation (pichli fasal)"))
            land_prep = c1.text_input(t("Land preparation", "Zameen ki tayyari"))
            sowing = c2.date_input(t("Sowing date", "Bijai ki tareekh"), value=date.today())
            seed = c3.text_input(t("Seed used (kg)", "Beej istemal (kg)"))
            fertilizer = c1.text_input(t("Fertilizer application", "Khaad"))
            spray = c2.text_input(t("Pesticide / spray record", "Spray record"))
            irrigation = c3.text_input(t("Irrigation schedule", "Pani / irrigation"))
            inspection = st.text_input(t("Inspection / disease record", "Inspection / bimari record"))
            h1, h2, h3 = st.columns(3)
            harvest = h1.number_input(t("Harvest (kg)", "Paidawar (kg)"), min_value=0.0, value=0.0)
            price = h2.number_input(t("Price per kg (PKR)", "Price per kg (PKR)"), min_value=0.0, value=0.0)
            cost = h3.number_input(t("Total cost (PKR)", "Total kharcha (PKR)"), min_value=0.0, value=0.0)
            if st.form_submit_button(t("Add crop record", "Fasal record add karein")):
                calc = crop_profit(harvest, acres, price, cost)
                st.session_state.crops.append({
                    "Crop": crop, "Variety": variety, "Season": season, "Field": field,
                    "Acres": acres, "Rotation": rotation, "Land prep": land_prep,
                    "Sowing": str(sowing), "Seed": seed, "Fertilizer": fertilizer,
                    "Spray": spray, "Irrigation": irrigation, "Disease": inspection,
                    "Harvest kg": harvest, "Yield/acre kg": calc["yield_per_acre_kg"],
                    "Revenue PKR": calc["revenue"], "Profit PKR": calc["profit"],
                    "Profit/acre PKR": calc["profit_per_acre"],
                })
                st.success(t("Crop record added.", "Fasal record add ho gaya."))
        if st.session_state.crops:
            st.dataframe(st.session_state.crops, use_container_width=True)
            total = sum(r["Profit PKR"] for r in st.session_state.crops)
            st.metric(t("Total crop profit (PKR)", "Total fasal profit (PKR)"), f"{total:,.0f}")
        else:
            st.info(t("No crop record yet. Add one above.", "Abhi koi fasal record nahi. Upar add karein."))

    # ---- Livestock ----
    with tab2:
        with st.form("animal_form"):
            c1, c2, c3 = st.columns(3)
            animal_id = c1.text_input(t("Animal ID / tag", "Janwar ID / tag"), "COW-01")
            animal_type = c2.selectbox(t("Animal", "Janwar"), ["Cow", "Buffalo", "Goat", "Sheep", "Other"])
            breed = c3.text_input(t("Breed", "Nasl / Breed"))
            age = c1.number_input(t("Age (years)", "Umar (saal)"), min_value=0.0, value=3.0, step=0.5)
            weight = c2.number_input(t("Weight (kg)", "Wazan (kg)"), min_value=0.0, value=0.0)
            purchase = c3.number_input(t("Purchase price (PKR)", "Kharid price (PKR)"), min_value=0.0, value=0.0)
            herd = c1.text_input(t("Herd / shed", "Herd / shed"))
            feed = c2.text_input(t("Feeding / feed consumption", "Feed / khurak"))
            vaccination = c3.text_input(t("Vaccination (name + date / pending)", "Vaccination (naam + tareekh / pending)"))
            medical = c1.text_input(t("Medical history", "Medical history"))
            breeding = c2.text_input(t("Breeding / reproduction", "Breeding record"))
            status = c3.selectbox(t("Status", "Halat"), ["Alive", "Sold", "Dead / mortality"])
            m1, m2, m3, m4 = st.columns(4)
            milk_day = m1.number_input(t("Milk (litres/day)", "Doodh (litre/roz)"), min_value=0.0, value=0.0)
            milk_price = m2.number_input(t("Milk price/litre (PKR)", "Doodh price/litre (PKR)"), min_value=0.0, value=0.0)
            days = m3.number_input(t("Days", "Din"), min_value=0, value=30)
            feed_cost = m4.number_input(t("Feed cost (PKR)", "Feed kharcha (PKR)"), min_value=0.0, value=0.0)
            other_cost = m1.number_input(t("Other cost (PKR)", "Dosra kharcha (PKR)"), min_value=0.0, value=0.0)
            sale_income = m2.number_input(t("Sale income (PKR)", "Sale income (PKR)"), min_value=0.0, value=0.0)
            if st.form_submit_button(t("Add animal record", "Janwar record add karein")):
                calc = livestock_profit(milk_day, milk_price, days, feed_cost, other_cost, sale_income)
                st.session_state.animals.append({
                    "ID": animal_id, "Animal": animal_type, "Breed": breed, "Age": age,
                    "Weight kg": weight, "Purchase PKR": purchase, "Herd/Shed": herd,
                    "Feed": feed, "Vaccination": vaccination, "Medical": medical,
                    "Breeding": breeding, "Status": status,
                    "Milk L/day": milk_day, "Milk income PKR": calc["milk_income"],
                    "Profit PKR": calc["profit"],
                })
                st.success(t("Animal record added.", "Janwar record add ho gaya."))
        if st.session_state.animals:
            st.dataframe(st.session_state.animals, use_container_width=True)
            total = sum(r["Profit PKR"] for r in st.session_state.animals)
            st.metric(t("Total livestock profit (PKR)", "Total janwar profit (PKR)"), f"{total:,.0f}")
        else:
            st.info(t("No animal record yet. Add one above.", "Abhi koi janwar record nahi. Upar add karein."))

    # ---- Agent advice ----
    with tab3:
        st.subheader(t("Ask the agent (from your records)", "Agent se poochein (aap ke record se)"))
        if not st.session_state.crops and not st.session_state.animals:
            st.info(t("Add a crop or animal record first, then advice will show here.",
                      "Pehle fasal ya janwar record add karein, phir mashwara yahan ayega."))
        for r in st.session_state.crops:
            st.write(f"**🌱 {r['Crop']} ({r['Field']})** — Yield/acre: {r['Yield/acre kg']} kg, Profit: PKR {r['Profit PKR']:,.0f}")
            for tip in crop_advice(r["Disease"], r["Irrigation"], r["Profit PKR"]):
                st.write("- " + tip)
        for r in st.session_state.animals:
            st.write(f"**🐄 {r['ID']} {r['Animal']}** — Milk: {r['Milk L/day']} L/day, Vaccination: {r['Vaccination'] or '—'}, Profit: PKR {r['Profit PKR']:,.0f}")
            for tip in livestock_advice(r["Vaccination"], r["Milk L/day"], r["Medical"]):
                st.write("- " + tip)
        st.caption(t("Note: advice is a simple record check, not a doctor/vet replacement.",
                     "Note: ye simple record check hai, doctor/vet ki jagah nahi."))


if __name__ == "__main__":
    if st is None:
        print("Install streamlit first: pip install -r requirements.txt")
    else:
        main()
