// Copyright (c) 2026, Thailand DMC and contributors
function dmc_convert(amount, from_curr, to_curr, thb_per_usd, inr_per_usd) {
	let amt = flt(amount);
	if (from_curr === to_curr || amt === 0) return amt;
	let t = flt(thb_per_usd) || 34.50;
	let i = flt(inr_per_usd) || 84.50;
	let usd = from_curr === 'USD' ? amt : (from_curr === 'THB' ? amt / t : amt / i);
	if (to_curr === 'USD') return +(usd).toFixed(2);
	if (to_curr === 'THB') return +(usd * t).toFixed(2);
	return +(usd * i).toFixed(2);
}

function fmt_num(n) {
	return (flt(n) || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function render_summary_banner(frm) {
	if (!frm.dashboard) return;
	let q_curr = frm.doc.quotation_currency || 'INR';
	let sym = q_curr === 'USD' ? '$' : (q_curr === 'THB' ? '฿' : '₹');
	let html = `
		<div style="display:flex;flex-wrap:wrap;gap:12px;padding:10px 4px;">
			<div style="flex:1;min-width:150px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:10px 14px;">
				<div style="font-size:11px;color:#64748b;text-transform:uppercase;">Grand Total (THB)</div>
				<div style="font-size:18px;font-weight:700;color:#0f172a;">฿ ${fmt_num(frm.doc.grand_total_thb)}</div>
				<div style="font-size:11px;color:#64748b;">Net: ฿ ${fmt_num(frm.doc.total_net_thb)}</div>
			</div>
			<div style="flex:1;min-width:150px;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;padding:10px 14px;">
				<div style="font-size:11px;color:#166534;text-transform:uppercase;">Grand Total (USD)</div>
				<div style="font-size:18px;font-weight:700;color:#14532d;">$ ${fmt_num(frm.doc.grand_total_usd)}</div>
				<div style="font-size:11px;color:#166534;">Net: $ ${fmt_num(frm.doc.total_net_usd)}</div>
			</div>
			<div style="flex:1;min-width:150px;background:#eff6ff;border:1px solid #bfdbfe;border-radius:8px;padding:10px 14px;">
				<div style="font-size:11px;color:#1e40af;text-transform:uppercase;">Grand Total (INR)</div>
				<div style="font-size:18px;font-weight:700;color:#1e3a8a;">₹ ${fmt_num(frm.doc.grand_total_inr)}</div>
				<div style="font-size:11px;color:#1e40af;">Net: ₹ ${fmt_num(frm.doc.total_net_inr)}</div>
			</div>
			<div style="flex:1;min-width:150px;background:#fefce8;border:1px solid #fde047;border-radius:8px;padding:10px 14px;">
				<div style="font-size:11px;color:#854d0e;text-transform:uppercase;">Per Pax (${q_curr})</div>
				<div style="font-size:18px;font-weight:700;color:#713f12;">${sym} ${fmt_num(frm.doc.per_adult_selling)}</div>
				<div style="font-size:11px;color:#854d0e;">1 USD = ${flt(frm.doc.roe_thb_per_usd).toFixed(2)} THB | ${flt(frm.doc.roe_inr_per_usd).toFixed(2)} INR</div>
			</div>
		</div>
	`;
	frm.dashboard.clear_headline();
	frm.dashboard.set_headline(html);
}

function recalc_all(frm) {
	let t = flt(frm.doc.roe_thb_per_usd) || 34.50;
	let i = flt(frm.doc.roe_inr_per_usd) || 84.50;
	frm.doc.roe_inr_per_thb = +(i / t).toFixed(6);

	let set_line = (row, native) => {
		let c = row.currency || 'THB';
		row.line_total_native = +(flt(native)).toFixed(2);
		row.line_total_thb = dmc_convert(native, c, 'THB', t, i);
		row.line_total_usd = dmc_convert(native, c, 'USD', t, i);
		row.line_total_inr = dmc_convert(native, c, 'INR', t, i);
	};

	let h_t = 0, h_u = 0, h_i = 0;
	(frm.doc.hotels || []).forEach(r => {
		let native = Math.max(cint(r.nights), 0) * (
			Math.max(cint(r.no_of_rooms), 0) * flt(r.room_rate)
			+ cint(r.extra_beds) * flt(r.extra_bed_rate)
			+ cint(r.cwb_count) * flt(r.cwb_rate)
			+ cint(r.cnb_count) * flt(r.cnb_rate)
		);
		set_line(r, native);
		h_t += r.line_total_thb; h_u += r.line_total_usd; h_i += r.line_total_inr;
	});

	let tr_t = 0, tr_u = 0, tr_i = 0;
	(frm.doc.transfers || []).forEach(r => {
		let native = Math.max(cint(r.qty_vehicles), 0) * flt(r.unit_rate);
		set_line(r, native);
		tr_t += r.line_total_thb; tr_u += r.line_total_usd; tr_i += r.line_total_inr;
	});

	let to_t = 0, to_u = 0, to_i = 0;
	(frm.doc.tours || []).forEach(r => {
		let native = cint(r.adults) * flt(r.adult_rate) + cint(r.children) * flt(r.child_rate) + cint(r.infants) * flt(r.infant_rate);
		set_line(r, native);
		to_t += r.line_total_thb; to_u += r.line_total_usd; to_i += r.line_total_inr;
	});

	let m_t = 0, m_u = 0, m_i = 0;
	(frm.doc.meals || []).forEach(r => {
		let native = cint(r.adults) * flt(r.adult_rate) + cint(r.children) * flt(r.child_rate);
		set_line(r, native);
		m_t += r.line_total_thb; m_u += r.line_total_usd; m_i += r.line_total_inr;
	});

	let ms_t = 0, ms_u = 0, ms_i = 0;
	(frm.doc.misc_services || []).forEach(r => {
		let native = Math.max(cint(r.qty), 0) * flt(r.unit_rate);
		set_line(r, native);
		ms_t += r.line_total_thb; ms_u += r.line_total_usd; ms_i += r.line_total_inr;
	});

	frm.doc.hotel_total_thb = +h_t.toFixed(2);
	frm.doc.transfer_total_thb = +tr_t.toFixed(2);
	frm.doc.tour_total_thb = +to_t.toFixed(2);
	frm.doc.meal_total_thb = +m_t.toFixed(2);
	frm.doc.misc_total_thb = +ms_t.toFixed(2);

	frm.doc.total_net_thb = +(h_t + tr_t + to_t + m_t + ms_t).toFixed(2);
	frm.doc.total_net_usd = +(h_u + tr_u + to_u + m_u + ms_u).toFixed(2);
	frm.doc.total_net_inr = +(h_i + tr_i + to_i + m_i + ms_i).toFixed(2);

	let total_pax = cint(frm.doc.adults) + cint(frm.doc.children_with_bed) + cint(frm.doc.children_no_bed) + cint(frm.doc.infants);
	frm.doc.total_pax = total_pax;
	let paying_pax = Math.max(cint(frm.doc.adults) + cint(frm.doc.children_with_bed) + cint(frm.doc.children_no_bed), 1);
	let q_curr = frm.doc.quotation_currency || 'INR';

	let markup_thb = 0;
	if (frm.doc.markup_type === 'Percentage') {
		markup_thb = frm.doc.total_net_thb * (flt(frm.doc.markup_value) / 100.0);
	} else if (frm.doc.markup_type === 'Fixed Per Pax') {
		markup_thb = dmc_convert(flt(frm.doc.markup_value) * paying_pax, q_curr, 'THB', t, i);
	} else {
		markup_thb = dmc_convert(flt(frm.doc.markup_value), q_curr, 'THB', t, i);
	}

	frm.doc.markup_thb = +markup_thb.toFixed(2);
	frm.doc.markup_usd = dmc_convert(markup_thb, 'THB', 'USD', t, i);
	frm.doc.markup_inr = dmc_convert(markup_thb, 'THB', 'INR', t, i);

	let sub_t = frm.doc.total_net_thb + frm.doc.markup_thb;
	let sub_u = frm.doc.total_net_usd + frm.doc.markup_usd;
	let sub_i = frm.doc.total_net_inr + frm.doc.markup_inr;

	let tax_pct = (frm.doc.apply_thailand_vat ? flt(frm.doc.thailand_vat_percent) : 0)
		+ flt(frm.doc.bank_fee_percent) + flt(frm.doc.india_gst_tcs_percent);

	frm.doc.tax_fee_thb = +(sub_t * (tax_pct / 100.0)).toFixed(2);
	frm.doc.tax_fee_usd = +(sub_u * (tax_pct / 100.0)).toFixed(2);
	frm.doc.tax_fee_inr = +(sub_i * (tax_pct / 100.0)).toFixed(2);

	frm.doc.grand_total_thb = +(sub_t + frm.doc.tax_fee_thb).toFixed(2);
	frm.doc.grand_total_usd = +(sub_u + frm.doc.tax_fee_usd).toFixed(2);
	frm.doc.grand_total_inr = +(sub_i + frm.doc.tax_fee_inr).toFixed(2);

	frm.doc.grand_total_selected = q_curr === 'THB' ? frm.doc.grand_total_thb : (q_curr === 'USD' ? frm.doc.grand_total_usd : frm.doc.grand_total_inr);
	frm.doc.per_adult_selling = +(frm.doc.grand_total_selected / paying_pax).toFixed(2);
	frm.doc.per_adult_only_selling = +(frm.doc.grand_total_selected / Math.max(cint(frm.doc.adults), 1)).toFixed(2);

	frm.refresh_fields();
	render_summary_banner(frm);
}

function fetch_latest_roe(frm) {
	frappe.call({
		method: 'thailand_dmc.thailand_dmc.doctype.dmc_currency_roe.dmc_currency_roe.get_latest_roe',
		callback(r) {
			if (r.message) {
				frm.set_value('roe_reference', r.message.name || '');
				frm.set_value('roe_thb_per_usd', flt(r.message.effective_thb_per_usd || r.message.thb_per_usd || 34.50));
				frm.set_value('roe_inr_per_usd', flt(r.message.effective_inr_per_usd || r.message.inr_per_usd || 84.50));
				recalc_all(frm);
				frappe.show_alert({ message: __('Latest ROE updated!'), indicator: 'green' });
			}
		}
	});
}

frappe.ui.form.on('DMC Quotation', {
	refresh(frm) {
		if (frm.doc.docstatus === 0) {
			frm.add_custom_button(__('Fetch Latest ROE'), () => fetch_latest_roe(frm), __('ROE'));
			frm.add_custom_button(__('Recalculate Totals'), () => recalc_all(frm));
		}
		if (frm.is_new() && !frm.doc.roe_thb_per_usd) {
			fetch_latest_roe(frm);
		}
		render_summary_banner(frm);
	},
	agent(frm) {
		if (frm.doc.agent) {
			frappe.db.get_value('DMC Agent', frm.doc.agent, ['default_currency', 'default_markup_percent'], (r) => {
				if (r) {
					if (r.default_currency) frm.set_value('quotation_currency', r.default_currency);
					if (r.default_markup_percent !== undefined) frm.set_value('markup_value', r.default_markup_percent);
					recalc_all(frm);
				}
			});
		}
	},
	travel_start_date(frm) { update_nights(frm); },
	travel_end_date(frm) { update_nights(frm); },
	adults(frm) { recalc_all(frm); },
	children_with_bed(frm) { recalc_all(frm); },
	children_no_bed(frm) { recalc_all(frm); },
	infants(frm) { recalc_all(frm); },
	quotation_currency(frm) { recalc_all(frm); },
	roe_thb_per_usd(frm) { recalc_all(frm); },
	roe_inr_per_usd(frm) { recalc_all(frm); },
	markup_type(frm) { recalc_all(frm); },
	markup_value(frm) { recalc_all(frm); },
	apply_thailand_vat(frm) { recalc_all(frm); },
	thailand_vat_percent(frm) { recalc_all(frm); },
	bank_fee_percent(frm) { recalc_all(frm); },
	india_gst_tcs_percent(frm) { recalc_all(frm); },
});

function update_nights(frm) {
	if (frm.doc.travel_start_date && frm.doc.travel_end_date) {
		let d = frappe.datetime.get_diff(frm.doc.travel_end_date, frm.doc.travel_start_date);
		frm.set_value('total_nights', Math.max(d, 0));
	}
}

frappe.ui.form.on('DMC Quotation Hotel', {
	hotel(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (!row.hotel) return;
		frappe.call({
			method: 'thailand_dmc.thailand_dmc.doctype.dmc_quotation.dmc_quotation.get_hotel_rate',
			args: { hotel: row.hotel },
			callback(r) {
				if (r.message) {
					Object.keys(r.message).forEach(k => frappe.model.set_value(cdt, cdn, k, r.message[k]));
					recalc_all(frm);
				}
			}
		});
	},
	nights(frm) { recalc_all(frm); },
	no_of_rooms(frm) { recalc_all(frm); },
	extra_beds(frm) { recalc_all(frm); },
	cwb_count(frm) { recalc_all(frm); },
	cnb_count(frm) { recalc_all(frm); },
	currency(frm) { recalc_all(frm); },
	room_rate(frm) { recalc_all(frm); },
	extra_bed_rate(frm) { recalc_all(frm); },
	cwb_rate(frm) { recalc_all(frm); },
	cnb_rate(frm) { recalc_all(frm); },
	hotels_remove(frm) { recalc_all(frm); },
});

frappe.ui.form.on('DMC Quotation Transfer', {
	transfer(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (!row.transfer) return;
		frappe.db.get_value('DMC Transfer', row.transfer, ['destination', 'vehicle_type', 'currency', 'net_rate'], (r) => {
			if (r) {
				frappe.model.set_value(cdt, cdn, 'destination', r.destination);
				frappe.model.set_value(cdt, cdn, 'vehicle_type', r.vehicle_type);
				frappe.model.set_value(cdt, cdn, 'currency', r.currency);
				frappe.model.set_value(cdt, cdn, 'unit_rate', flt(r.net_rate));
				recalc_all(frm);
			}
		});
	},
	qty_vehicles(frm) { recalc_all(frm); },
	currency(frm) { recalc_all(frm); },
	unit_rate(frm) { recalc_all(frm); },
	transfers_remove(frm) { recalc_all(frm); },
});

frappe.ui.form.on('DMC Quotation Tour', {
	tour(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (!row.tour) return;
		frappe.db.get_value('DMC Tour Activity', row.tour, ['destination', 'tour_type', 'currency', 'adult_net_rate', 'child_net_rate', 'infant_net_rate'], (r) => {
			if (r) {
				frappe.model.set_value(cdt, cdn, 'destination', r.destination);
				frappe.model.set_value(cdt, cdn, 'tour_type', r.tour_type);
				frappe.model.set_value(cdt, cdn, 'currency', r.currency);
				frappe.model.set_value(cdt, cdn, 'adult_rate', flt(r.adult_net_rate));
				frappe.model.set_value(cdt, cdn, 'child_rate', flt(r.child_net_rate));
				frappe.model.set_value(cdt, cdn, 'infant_rate', flt(r.infant_net_rate));
				frappe.model.set_value(cdt, cdn, 'adults', cint(frm.doc.adults) || 2);
				frappe.model.set_value(cdt, cdn, 'children', cint(frm.doc.children_with_bed) + cint(frm.doc.children_no_bed));
				frappe.model.set_value(cdt, cdn, 'infants', cint(frm.doc.infants));
				recalc_all(frm);
			}
		});
	},
	adults(frm) { recalc_all(frm); },
	children(frm) { recalc_all(frm); },
	infants(frm) { recalc_all(frm); },
	currency(frm) { recalc_all(frm); },
	adult_rate(frm) { recalc_all(frm); },
	child_rate(frm) { recalc_all(frm); },
	infant_rate(frm) { recalc_all(frm); },
	tours_remove(frm) { recalc_all(frm); },
});

frappe.ui.form.on('DMC Quotation Meal', {
	meal(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (!row.meal) return;
		frappe.db.get_value('DMC Meal Restaurant', row.meal, ['destination', 'meal_type', 'currency', 'adult_net_rate', 'child_net_rate'], (r) => {
			if (r) {
				frappe.model.set_value(cdt, cdn, 'destination', r.destination);
				frappe.model.set_value(cdt, cdn, 'meal_type', r.meal_type);
				frappe.model.set_value(cdt, cdn, 'currency', r.currency);
				frappe.model.set_value(cdt, cdn, 'adult_rate', flt(r.adult_net_rate));
				frappe.model.set_value(cdt, cdn, 'child_rate', flt(r.child_net_rate));
				frappe.model.set_value(cdt, cdn, 'adults', cint(frm.doc.adults) || 2);
				frappe.model.set_value(cdt, cdn, 'children', cint(frm.doc.children_with_bed) + cint(frm.doc.children_no_bed));
				recalc_all(frm);
			}
		});
	},
	adults(frm) { recalc_all(frm); },
	children(frm) { recalc_all(frm); },
	currency(frm) { recalc_all(frm); },
	adult_rate(frm) { recalc_all(frm); },
	child_rate(frm) { recalc_all(frm); },
	meals_remove(frm) { recalc_all(frm); },
});

frappe.ui.form.on('DMC Quotation Misc', {
	service(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (!row.service) return;
		frappe.db.get_value('DMC Visa Misc', row.service, ['category', 'charge_basis', 'currency', 'net_rate'], (r) => {
			if (r) {
				frappe.model.set_value(cdt, cdn, 'category', r.category);
				frappe.model.set_value(cdt, cdn, 'charge_basis', r.charge_basis);
				frappe.model.set_value(cdt, cdn, 'currency', r.currency);
				frappe.model.set_value(cdt, cdn, 'unit_rate', flt(r.net_rate));
				let qty = r.charge_basis === 'Per Pax' ? (cint(frm.doc.total_pax) || 1) : (r.charge_basis === 'Per Day' ? (cint(frm.doc.total_nights) || 1) : 1);
				frappe.model.set_value(cdt, cdn, 'qty', qty);
				recalc_all(frm);
			}
		});
	},
	qty(frm) { recalc_all(frm); },
	currency(frm) { recalc_all(frm); },
	unit_rate(frm) { recalc_all(frm); },
	misc_services_remove(frm) { recalc_all(frm); },
});
