# Copyright (c) 2026, Thailand DMC and contributors
# Idempotent starter data seeded automatically on app install.

import frappe
from frappe.utils import today


def setup_sample_data():
	try:
		_seed_destinations()
		_seed_roe()
		_seed_agents()
		_seed_hotels()
		_seed_transfers()
		_seed_tours()
		_seed_meals()
		_seed_misc()
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Thailand DMC Seed Data Error")


def _seed_destinations():
	rows = [
		("Bangkok", "Central", "BKK"),
		("Pattaya", "Eastern", "UTP"),
		("Phuket", "Southern", "HKT"),
		("Krabi", "Southern", "KBV"),
		("Chiang Mai", "Northern", "CNX"),
		("Koh Samui", "Islands", "USM"),
	]
	for name, region, iata in rows:
		if not frappe.db.exists("DMC Destination", name):
			frappe.get_doc({
				"doctype": "DMC Destination",
				"destination_name": name,
				"region": region,
				"airport_code": iata,
				"default_vat_percent": 7,
				"is_active": 1,
			}).insert(ignore_permissions=True)


def _seed_roe():
	if not frappe.db.exists("DMC Currency ROE", {"is_active": 1}):
		frappe.get_doc({
			"doctype": "DMC Currency ROE",
			"effective_date": today(),
			"is_active": 1,
			"source": "Default Starter Rate",
			"thb_per_usd": 34.50,
			"inr_per_usd": 84.50,
			"buffer_percent": 0.5,
			"notes": "Update daily with live bank/ROE desk rates.",
		}).insert(ignore_permissions=True)


def _seed_agents():
	agents = [
		{
			"agent_name": "Sunrise Holidays Mumbai",
			"contact_person": "Rajesh Sharma",
			"city": "Mumbai",
			"country": "India",
			"default_currency": "INR",
			"default_markup_percent": 10,
		},
		{
			"agent_name": "Global Escape Travels",
			"contact_person": "Anita Verma",
			"city": "New Delhi",
			"country": "India",
			"default_currency": "USD",
			"default_markup_percent": 12,
		},
	]
	for a in agents:
		if not frappe.db.exists("DMC Agent", a["agent_name"]):
			frappe.get_doc({"doctype": "DMC Agent", **a}).insert(ignore_permissions=True)


def _seed_hotels():
	hotels = [
		{
			"hotel_name": "Ambassador Hotel Bangkok",
			"destination": "Bangkok",
			"star_rating": "4 Star",
			"zone": "Sukhumvit Soi 11",
			"room_rates": [
				{"room_category": "Standard Room", "meal_plan": "BB", "season": "High", "currency": "THB", "dbl_rate": 2400, "extra_bed_rate": 1100, "cwb_rate": 900, "cnb_rate": 350},
				{"room_category": "Tower Deluxe", "meal_plan": "BB", "season": "High", "currency": "THB", "dbl_rate": 2900, "extra_bed_rate": 1200, "cwb_rate": 950, "cnb_rate": 350},
			],
		},
		{
			"hotel_name": "Golden Sea Pattaya",
			"destination": "Pattaya",
			"star_rating": "4 Star",
			"zone": "Central Pattaya",
			"room_rates": [
				{"room_category": "Superior Room", "meal_plan": "BB", "season": "High", "currency": "THB", "dbl_rate": 1800, "extra_bed_rate": 850, "cwb_rate": 700, "cnb_rate": 250},
			],
		},
		{
			"hotel_name": "Deevana Plaza Phuket Patong",
			"destination": "Phuket",
			"star_rating": "4 Star",
			"zone": "Patong Beach",
			"room_rates": [
				{"room_category": "Deluxe Room", "meal_plan": "BB", "season": "High", "currency": "THB", "dbl_rate": 3400, "extra_bed_rate": 1400, "cwb_rate": 1100, "cnb_rate": 400},
			],
		},
		{
			"hotel_name": "Aonang Villa Resort Krabi",
			"destination": "Krabi",
			"star_rating": "4 Star",
			"zone": "Ao Nang Beach",
			"room_rates": [
				{"room_category": "Superior Room", "meal_plan": "BB", "season": "High", "currency": "THB", "dbl_rate": 3200, "extra_bed_rate": 1300, "cwb_rate": 1000, "cnb_rate": 350},
			],
		},
	]
	for h in hotels:
		if not frappe.db.exists("DMC Hotel", h["hotel_name"]):
			frappe.get_doc({"doctype": "DMC Hotel", **h}).insert(ignore_permissions=True)


def _seed_transfers():
	rows = [
		("BKK Airport to Bangkok Hotel (Van)", "Bangkok", "Airport Arrival", "Toyota Commuter Van (1-9 Pax)", 9, "THB", 1100),
		("Bangkok to Pattaya Intercity (Van)", "Pattaya", "Intercity", "Toyota Commuter Van (1-9 Pax)", 9, "THB", 2200),
		("Pattaya to BKK Airport (Van)", "Pattaya", "Airport Departure", "Toyota Commuter Van (1-9 Pax)", 9, "THB", 2200),
		("HKT Airport to Patong Hotel (Van)", "Phuket", "Airport Arrival", "Toyota Commuter Van (1-9 Pax)", 9, "THB", 1000),
		("KBV Airport to Ao Nang Hotel (Van)", "Krabi", "Airport Arrival", "Toyota Commuter Van (1-9 Pax)", 9, "THB", 900),
	]
	for name, dest, ttype, vtype, maxp, curr, rate in rows:
		if not frappe.db.exists("DMC Transfer", name):
			frappe.get_doc({
				"doctype": "DMC Transfer",
				"transfer_name": name,
				"destination": dest,
				"transfer_type": ttype,
				"vehicle_type": vtype,
				"max_pax": maxp,
				"currency": curr,
				"net_rate": rate,
			}).insert(ignore_permissions=True)


def _seed_tours():
	rows = [
		("Coral Island Tour with Lunch (SIC)", "Pattaya", "SIC (Shared)", "Full Day", "THB", 650, 500, 1),
		("Alcazar Cabaret Show - Normal Seat", "Pattaya", "SIC (Shared)", "Evening", "THB", 700, 600, 0),
		("Safari World + Marine Park with Lunch", "Bangkok", "SIC (Shared)", "Full Day", "THB", 1350, 1150, 1),
		("Chao Phraya Princess Dinner Cruise", "Bangkok", "SIC (Shared)", "Evening", "THB", 1100, 900, 0),
		("Phi Phi Island Speedboat Tour with Lunch", "Phuket", "SIC (Shared)", "Full Day", "THB", 1450, 1100, 1),
		("Four Island Longtail Boat Tour (Krabi)", "Krabi", "SIC (Shared)", "Full Day", "THB", 950, 750, 1),
	]
	for name, dest, ttype, dur, curr, arate, crate, lunch in rows:
		if not frappe.db.exists("DMC Tour Activity", name):
			frappe.get_doc({
				"doctype": "DMC Tour Activity",
				"tour_name": name,
				"destination": dest,
				"tour_type": ttype,
				"duration": dur,
				"currency": curr,
				"adult_net_rate": arate,
				"child_net_rate": crate,
				"includes_lunch": lunch,
			}).insert(ignore_permissions=True)


def _seed_meals():
	rows = [
		("Indian Dinner Buffet - Bangkok", "Bangkok", "Indian Veg / Non-Veg", "Dinner", "THB", 380, 280),
		("Indian Dinner Buffet - Pattaya", "Pattaya", "Indian Veg / Non-Veg", "Dinner", "THB", 350, 250),
		("Indian Dinner Buffet - Phuket", "Phuket", "Indian Veg / Non-Veg", "Dinner", "THB", 420, 300),
	]
	for name, dest, cuisine, mtype, curr, arate, crate in rows:
		if not frappe.db.exists("DMC Meal Restaurant", name):
			frappe.get_doc({
				"doctype": "DMC Meal Restaurant",
				"meal_name": name,
				"destination": dest,
				"cuisine": cuisine,
				"meal_type": mtype,
				"currency": curr,
				"adult_net_rate": arate,
				"child_net_rate": crate,
			}).insert(ignore_permissions=True)


def _seed_misc():
	rows = [
		("English Speaking Tour Guide (Full Day)", "Tour Guide", "Per Day", "THB", 1800),
		("Thailand Tourist SIM Card (7 Days)", "SIM Card / eSIM", "Per Pax", "THB", 299),
		("Airport Fast Track Immigration", "Airport Fast Track", "Per Pax", "THB", 1200),
		("Travel Insurance (Standard)", "Travel Insurance", "Per Pax", "INR", 650),
	]
	for name, cat, basis, curr, rate in rows:
		if not frappe.db.exists("DMC Visa Misc", name):
			frappe.get_doc({
				"doctype": "DMC Visa Misc",
				"service_name": name,
				"category": cat,
				"charge_basis": basis,
				"currency": curr,
				"net_rate": rate,
			}).insert(ignore_permissions=True)
