# Crop + Livestock Management Agent

Streamlit app for hackathon demo. Simple Urdu (Roman) / English, no API key, no login.

## Run
```
pip install -r requirements.txt
streamlit run app.py
```
Or upload `app.py` + `requirements.txt` to GitHub, then deploy on Streamlit Cloud.

## Features
- Farm Structure: fake demo example with multiple companies/business units, multiple farms, farm location + GPS latitude/longitude/boundary, fields/blocks/plots, land ownership + lease records, farm-wise managers and budgets. Company → Farm → Field/Block/Plot, with totals for companies, farms, acres and budget. All example names, GPS, lease, managers and budgets are fake.
- Crop: crop/variety, season, rotation, field planning, land prep, sowing, seed, fertilizer, spray, irrigation, inspection/disease, harvest, yield per acre, profit.
- Livestock: animal ID, breed/age/weight/purchase, herd/shed, feed, vaccination, medical, breeding, milk/day + milk income, mortality/sales status, profit.
- Agent Advice tab: simple rule-based tips from records (disease note, rain/spray wait, negative profit, vaccination pending, low milk).
- Records add/view in tables during the session (demo only, no database).

Note: advice is a simple record check, not a doctor/vet replacement.
