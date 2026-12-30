# Thailand DMC — Frappe Custom App (Phase 1)

Complete **Quotation Builder + All Masters + Multi-Currency (USD / THB / INR) ROE** custom app for **Frappe v15 / ERPNext v15 / Frappe Cloud**.

## Included DocTypes

### Masters
1. **DMC Destination** — Cities/regions (Bangkok, Pattaya, Phuket, Krabi, Chiang Mai, Koh Samui), IATA codes, default VAT %.
2. **DMC Currency ROE** — Daily exchange rate master with **USD Pivot**, auto cross-rates (`THB ↔ USD ↔ INR`), optional FX buffer %, and Active flag.
3. **DMC Agent** — B2B Travel Agent / Client master with default billing currency (`INR`/`USD`/`THB`), default markup %, credit limit, tax/GST ID.
4. **DMC Hotel** + **DMC Hotel Room Rate** — Contracted hotel rates by room category, meal plan (`RO/BB/HB/FB/AI`), season, currency, SGL/DBL/TPL, Extra Bed, CWB, CNB, weekend surcharge, gala dinner.
5. **DMC Transfer** — Airport, intercity, disposal & pier transfers by vehicle type (Sedan, SUV, Commuter Van, Alphard, Coach, Ferry).
6. **DMC Tour Activity** — SIC / Private / Ticket-only excursions with adult/child/infant net rates, lunch flag, inclusions/exclusions.
7. **DMC Meal Restaurant** — Restaurant/meal master (Indian Pure Veg, Jain, Non-Veg, Thai, Seafood, Gala Dinner).
8. **DMC Visa Misc** — E-Visa, tour guides, travel insurance, SIM/eSIM, fast track, porterage, honeymoon setups.

### Quotation Builder
- **DMC Quotation** (`TH-QTN-.YYYY.-.####`, submittable):
  - Multi-section builder: Hotels, Transfers, Tours, Meals, Visa & Misc.
  - Auto-populates rates from masters on selection.
  - **Snapshot & Freeze ROE** (`USD` / `THB` / `INR`) so old quotes stay unchanged when rates move.
  - Live dashboard headline showing **Grand Total & Net Cost in THB, USD, and INR side-by-side** + **Per Pax selling price**.
  - Markup (Percentage / Fixed Per Pax / Fixed Total), optional Thailand VAT %, Bank/Remittance Fee %, India GST/TCS %.
  - Ready-to-send **DMC Quotation Itinerary** print format (PDF/Email/WhatsApp).

### Auto-Seeded Starter Data
On `bench install-app thailand_dmc`, sample destinations, active ROE (`1 USD = 34.50 THB`, `1 USD = 84.50 INR`), 2 agents, 4 hotels, 5 transfers, 6 tours, 3 restaurants, and 4 misc services are seeded automatically.

## Install on Frappe Cloud

1. Push this `thailand_dmc/` folder to a GitHub repository.
2. In **Frappe Cloud Dashboard → Bench Group → Apps → Add App**, connect your GitHub repo and install `thailand_dmc`.
3. Add `thailand_dmc` to your Site → **Migrate** will create all DocTypes, Workspace, Print Format, and seed sample masters automatically.

### Or Local Bench Install
```bash
bench get-app <your-github-repo-url>
bench --site <your-site-name> install-app thailand_dmc
bench --site <your-site-name> migrate
```
