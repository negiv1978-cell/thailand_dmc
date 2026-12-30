# Copyright (c) 2026, Thailand DMC and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today


class DmcCurrencyRoe(Document):
	def validate(self):
		# Ensure positive base rates
		if flt(self.thb_per_usd) <= 0:
			frappe.throw("THB per 1 USD must be greater than 0")
		if flt(self.inr_per_usd) <= 0:
			frappe.throw("INR per 1 USD must be greater than 0")

		# Auto-compute all cross rates if not manually overridden
		self.inr_per_thb = round(flt(self.inr_per_usd) / flt(self.thb_per_usd), 6)
		self.usd_per_thb = round(1.0 / flt(self.thb_per_usd), 6)
		self.usd_per_inr = round(1.0 / flt(self.inr_per_usd), 6)
		self.thb_per_inr = round(flt(self.thb_per_usd) / flt(self.inr_per_usd), 6)

		# Apply optional buffer % for quotation safety margin
		buf = flt(self.buffer_percent) / 100.0
		self.effective_thb_per_usd = round(flt(self.thb_per_usd) * (1.0 - buf), 4)
		self.effective_inr_per_usd = round(flt(self.inr_per_usd) * (1.0 + buf), 4)
		self.effective_inr_per_thb = round(flt(self.effective_inr_per_usd) / flt(self.effective_thb_per_usd), 6) if flt(self.effective_thb_per_usd) > 0 else self.inr_per_thb

		# If marked active, deactivate other active ROE records for cleanliness
		if self.is_active:
			frappe.db.sql(
				"""UPDATE `tabDMC Currency ROE` SET is_active = 0 WHERE name != %s AND is_active = 1""",
				(self.name or "",),
			)


@frappe.whitelist()
def get_latest_roe():
	"""Return the active (or latest by effective_date) ROE record."""
	records = frappe.get_all(
		"DMC Currency ROE",
		filters={"is_active": 1},
		fields=[
			"name", "effective_date", "thb_per_usd", "inr_per_usd", "inr_per_thb",
			"usd_per_thb", "usd_per_inr", "thb_per_inr", "buffer_percent",
			"effective_thb_per_usd", "effective_inr_per_usd", "effective_inr_per_thb",
		],
		order_by="effective_date desc, modified desc",
		limit=1,
	)
	if not records:
		records = frappe.get_all(
			"DMC Currency ROE",
			fields=[
				"name", "effective_date", "thb_per_usd", "inr_per_usd", "inr_per_thb",
				"usd_per_thb", "usd_per_inr", "thb_per_inr", "buffer_percent",
				"effective_thb_per_usd", "effective_inr_per_usd", "effective_inr_per_thb",
			],
			order_by="effective_date desc, modified desc",
			limit=1,
		)
	if records:
		return records[0]
	return {
		"name": None,
		"effective_date": today(),
		"thb_per_usd": 34.50,
		"inr_per_usd": 84.50,
		"inr_per_thb": round(84.50 / 34.50, 6),
		"usd_per_thb": round(1.0 / 34.50, 6),
		"usd_per_inr": round(1.0 / 84.50, 6),
		"thb_per_inr": round(34.50 / 84.50, 6),
		"buffer_percent": 0.0,
		"effective_thb_per_usd": 34.50,
		"effective_inr_per_usd": 84.50,
		"effective_inr_per_thb": round(84.50 / 34.50, 6),
	}


@frappe.whitelist()
def convert_currency(amount, from_currency, to_currency, thb_per_usd=None, inr_per_usd=None):
	"""Convert amount between USD, THB, and INR using supplied or active ROE."""
	amt = flt(amount)
	if from_currency == to_currency or amt == 0:
		return amt
	if not thb_per_usd or not inr_per_usd:
		roe = get_latest_roe()
		thb_per_usd = flt(roe.get("effective_thb_per_usd") or roe.get("thb_per_usd") or 34.50)
		inr_per_usd = flt(roe.get("effective_inr_per_usd") or roe.get("inr_per_usd") or 84.50)
	else:
		thb_per_usd = flt(thb_per_usd)
		inr_per_usd = flt(inr_per_usd)

	# Convert source to USD pivot
	if from_currency == "USD":
		usd_val = amt
	elif from_currency == "THB":
		usd_val = amt / thb_per_usd if thb_per_usd else 0
	elif from_currency == "INR":
		usd_val = amt / inr_per_usd if inr_per_usd else 0
	else:
		usd_val = amt

	# Convert USD pivot to target
	if to_currency == "USD":
		return round(usd_val, 2)
	elif to_currency == "THB":
		return round(usd_val * thb_per_usd, 2)
	elif to_currency == "INR":
		return round(usd_val * inr_per_usd, 2)
	return round(usd_val, 2)
