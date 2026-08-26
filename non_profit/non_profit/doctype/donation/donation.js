// Copyright (c) 2021, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.ui.form.on('Donation', {
	refresh: function(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.paid) {
			frm.add_custom_button(__('Create Payment Entry'), function() {
				frm.events.make_payment_entry(frm);
			});
		}
		// الإيصال بيتبعت تلقائيًا مرة واحدة عند تعليم «مدفوع» —
		// الزر ده للإعادة اليدوية فقط
		if (!frm.is_new() && frm.doc.paid) {
			const label = frm.doc.receipt_emailed_on
				? __('إعادة إرسال الإيصال بالبريد')
				: __('إرسال الإيصال بالبريد');
			frm.add_custom_button(label, function() {
				frappe.call({
					method: 'non_profit.horizon.receipt_email.resend_receipt',
					args: { donation: frm.doc.name },
					freeze: true,
					freeze_message: __('جارٍ الإرسال...'),
					callback: function(r) {
						if (r.message && r.message.email) {
							frappe.show_alert({
								message: __('اتبعت الإيصال إلى {0}', [r.message.email]),
								indicator: 'green'
							});
							frm.reload_doc();
						}
					}
				});
			});
		}
	},

	make_payment_entry: function(frm) {
		return frappe.call({
			method: 'non_profit.non_profit.custom_doctype.payment_entry.get_donation_payment_entry',
			args: {
				'dt': frm.doc.doctype,
				'dn': frm.doc.name
			},
			callback: function(r) {
				var doc = frappe.model.sync(r.message);
				frappe.set_route('Form', doc[0].doctype, doc[0].name);
			}
		});
	},
});
