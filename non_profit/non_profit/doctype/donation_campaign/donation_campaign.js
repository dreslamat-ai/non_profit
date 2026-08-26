frappe.ui.form.on("Donation Campaign", {
	refresh(frm) {
		if (frm.doc.__onload) {
			const c = frm.doc.__onload.collected_amount || 0;
			const n = frm.doc.__onload.donor_count || 0;
			const p = frm.doc.__onload.pledged_amount || 0;
			const pct = frm.doc.goal_amount ? Math.min(100, Math.round((c / frm.doc.goal_amount) * 100)) : null;
			frm.dashboard.add_indicator(
				__("المتحصَّل: {0}", [format_currency(c)]) + (pct !== null ? ` (${pct}%)` : ""),
				pct !== null && pct >= 100 ? "green" : "blue"
			);
			frm.dashboard.add_indicator(__("عدد المتبرعين: {0}", [n]), "grey");
			if (p > 0) {
				frm.dashboard.add_indicator(__("قيد التحصيل: {0}", [format_currency(p)]), "orange");
			}
		}
	},
});
