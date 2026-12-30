# Copyright (c) 2026, Thailand DMC and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import date_diff, flt, cint
from thailand_dmc.thailand_dmc.doctype.dmc_currency_roe.dmc_currency_roe import (
	convert_currency,
	get_latest_roe,
)


class DmcQuotation(Document):
	def validate(self):
		self.set_pax_and_nights()
		self.ensure_roe_snapshot()
		self.calculate_all_totals()

	def set_pax_and_nights(self):
		if self.travel_start_date and self.travel_end_date:
			diff = date_diff(self.travel_end_date, self.travel_start_date)
			self.total_nights = max(diff, 0)
		self.total_pax = cint(self.adults) + cint(self.children_with_bed) + cint(self.children_no_bed) + cint(self.infants)

	def ensure_roe_snapshot(self):
		if not self.freeze_roe and (not flt(self.roe_thb_per_usd) or not flt(self.roe_inr_per_usd)):
			roe = get_latest_roe()
			self.roe_reference = roe.get("name")
			self.roe_thb_per_usd = flt(roe.get("effective_thb_per_usd") or roe.get("thb_per_usd") or 34.50)
			self.roe_inr_per_usd = flt(roe.get("effective_inr_per_usd") or roe.get("inr_per_usd") or 84.50)

		if flt(self.roe_thb_per_usd) <= 0:
			self.roe_thb_per_usd = 34.50
		if flt(self.roe_inr_per_usd) <= 0:
			self.roe_inr_per_usd = 84.50
		self.roe_inr_per_thb = round(flt(self.roe_inr_per_usd) / flt(self.roe_thb_per_usd), 6)

	def _conv(self, amount, from_curr, to_curr):
		return convert_currency(
			amount,
			from_curr,
			to_curr,
			thb_per_usd=self.roe_thb_per_usd,
			inr_per_usd=self.roe_inr_per_usd,
		)

	def _convert_line(self, row, native_total):
		curr = row.currency or "THB"
		row.line_total_native = round(flt(native_total), 2)
		row.line_total_thb = self._conv(native_total, curr, "THB")
		row.line_total_usd = self._conv(native_total, curr, "USD")
		row.line_total_inr = self._conv(native_total, curr, "INR")

	def calculate_all_totals(self):
		hotel_thb = hotel_usd = hotel_inr = 0.0
		for r in self.hotels or []:
			nights = max(cint(r.nights), 0)
			rooms = max(cint(r.no_of_rooms), 0)
			native = nights * (
				rooms * flt(r.room_rate)
				+ cint(r.extra_beds) * flt(r.extra_bed_rate)
				+ cint(r.cwb_count) * flt(r.cwb_rate)
				+ cint(r.cnb_count) * flt(r.cnb_rate)
			)
			self._convert_line(r, native)
			hotel_thb += flt(r.line_total_thb)
			hotel_usd += flt(r.line_total_usd)
			hotel_inr += flt(r.line_total_inr)

		trf_thb = trf_usd = trf_inr = 0.0
		for r in self.transfers or []:
			native = max(cint(r.qty_vehicles), 0) * flt(r.unit_rate)
			self._convert_line(r, native)
			trf_thb += flt(r.line_total_thb)
			trf_usd += flt(r.line_total_usd)
			trf_inr += flt(r.line_total_inr)

		tour_thb = tour_usd = tour_inr = 0.0
		for r in self.tours or []:
			native = (
				cint(r.adults) * flt(r.adult_rate)
				+ cint(r.children) * flt(r.child_rate)
				+ cint(r.infants) * flt(r.infant_rate)
			)
			self._convert_line(r, native)
			tour_thb += flt(r.line_total_thb)
			tour_usd += flt(r.line_total_usd)
			tour_inr += flt(r.line_total_inr)

		meal_thb = meal_usd = meal_inr = 0.0
		for r in self.meals or []:
			native = cint(r.adults) * flt(r.adult_rate) + cint(r.children) * flt(r.child_rate)
			self._convert_line(r, native)
			meal_thb += flt(r.line_total_thb)
			meal_usd += flt(r.line_total_usd)
			meal_inr += flt(r.line_total_inr)

		misc_thb = misc_usd = misc_inr = 0.0
		for r in self.misc_services or []:
			native = max(cint(r.qty), 0) * flt(r.unit_rate)
			self._convert_line(r, native)
			misc_thb += flt(r.line_total_thb)
			misc_usd += flt(r.line_total_usd)
			misc_inr += flt(r.line_total_inr)

		# Store THB subtotals for quick review
		self.hotel_total_thb = round(hotel_thb, 2)
		self.transfer_total_thb = round(trf_thb, 2)
		self.tour_total_thb = round(tour_thb, 2)
		self.meal_total_thb = round(meal_thb, 2)
		self.misc_total_thb = round(misc_thb, 2)

		self.total_net_thb = round(hotel_thb + trf_thb + tour_thb + meal_thb + misc_thb, 2)
		self.total_net_usd = round(hotel_usd + trf_usd + tour_usd + meal_usd + misc_usd, 2)
		self.total_net_inr = round(hotel_inr + trf_inr + tour_inr + meal_inr + misc_inr, 2)

		# Compute markup in THB pivot, then convert to USD/INR
		paying_pax = max(cint(self.adults) + cint(self.children_with_bed) + cint(self.children_no_bed), 1)
		q_curr = self.quotation_currency or "INR"
		if self.markup_type == "Percentage":
			markup_thb = self.total_net_thb * (flt(self.markup_value) / 100.0)
		elif self.markup_type == "Fixed Per Pax":
			markup_native = flt(self.markup_value) * paying_pax
			markup_thb = self._conv(markup_native, q_curr, "THB")
		else:  # Fixed Total
			markup_thb = self._conv(flt(self.markup_value), q_curr, "THB")

		self.markup_thb = round(markup_thb, 2)
		self.markup_usd = self._conv(markup_thb, "THB", "USD")
		self.markup_inr = self._conv(markup_thb, "THB", "INR")

		sub_thb = self.total_net_thb + self.markup_thb
		sub_usd = self.total_net_usd + self.markup_usd
		sub_inr = self.total_net_inr + self.markup_inr

		# Optional taxes & bank remittance fee
		tax_pct = (
			(flt(self.thailand_vat_percent) if self.apply_thailand_vat else 0.0)
			+ flt(self.bank_fee_percent)
			+ flt(self.india_gst_tcs_percent)
		)
		self.tax_fee_thb = round(sub_thb * (tax_pct / 100.0), 2)
		self.tax_fee_usd = round(sub_usd * (tax_pct / 100.0), 2)
		self.tax_fee_inr = round(sub_inr * (tax_pct / 100.0), 2)

		self.grand_total_thb = round(sub_thb + self.tax_fee_thb, 2)
		self.grand_total_usd = round(sub_usd + self.tax_fee_usd, 2)
		self.grand_total_inr = round(sub_inr + self.tax_fee_inr, 2)

		if q_curr == "THB":
			self.grand_total_selected = self.grand_total_thb
		elif q_curr == "USD":
			self.grand_total_selected = self.grand_total_usd
		else:
			self.grand_total_selected = self.grand_total_inr

		adult_div = max(cint(self.adults), 1)
		self.per_adult_selling = round(flt(self.grand_total_selected) / paying_pax, 2)
		self.per_adult_only_selling = round(flt(self.grand_total_selected) / adult_div, 2)


@frappe.whitelist()
def get_hotel_rate(hotel, room_category=None, meal_plan=None):
	doc = frappe.get_doc("DMC Hotel", hotel)
	rate_row = None
	for r in doc.room_rates or []:
		if room_category and r.room_category != room_category:
			continue
		if meal_plan and r.meal_plan != meal_plan:
			continue
		rate_row = r
		break
	if not rate_row and doc.room_rates:
		rate_row = doc.room_rates[0]
	if rate_row:
		return {
			"destination": doc.destination,
			"room_category": rate_row.room_category,
			"meal_plan": rate_row.meal_plan,
			"currency": rate_row.currency,
			"room_rate": flt(rate_row.dbl_rate),
			"extra_bed_rate": flt(rate_row.extra_bed_rate),
			"cwb_rate": flt(rate_row.cwb_rate),
			"cnb_rate": flt(rate_row.cnb_rate),
		}
	return {"destination": doc.destination, "currency": doc.default_currency or "THB"}
