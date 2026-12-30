// Copyright (c) 2026, Thailand DMC and contributors
frappe.ui.form.on('DMC Currency ROE', {
	thb_per_usd(frm) { compute_cross_rates(frm); },
	inr_per_usd(frm) { compute_cross_rates(frm); },
	buffer_percent(frm) { compute_cross_rates(frm); },
});

function compute_cross_rates(frm) {
	let thb_usd = flt(frm.doc.thb_per_usd);
	let inr_usd = flt(frm.doc.inr_per_usd);
	let buf = flt(frm.doc.buffer_percent) / 100.0;
	if (thb_usd > 0 && inr_usd > 0) {
		frm.set_value('inr_per_thb', +(inr_usd / thb_usd).toFixed(6));
		frm.set_value('usd_per_thb', +(1 / thb_usd).toFixed(6));
		frm.set_value('usd_per_inr', +(1 / inr_usd).toFixed(6));
		frm.set_value('thb_per_inr', +(thb_usd / inr_usd).toFixed(6));
		let eff_thb_usd = +(thb_usd * (1 - buf)).toFixed(4);
		let eff_inr_usd = +(inr_usd * (1 + buf)).toFixed(4);
		frm.set_value('effective_thb_per_usd', eff_thb_usd);
		frm.set_value('effective_inr_per_usd', eff_inr_usd);
		frm.set_value('effective_inr_per_thb', +(eff_inr_usd / eff_thb_usd).toFixed(6));
	}
}
