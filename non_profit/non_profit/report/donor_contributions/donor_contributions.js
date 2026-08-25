frappe.query_reports["Donor Contributions"] = {
	filters: [
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date" },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date" },
		{ fieldname: "donation_campaign", label: __("Donation Campaign"), fieldtype: "Link", options: "Donation Campaign" },
	],
};
