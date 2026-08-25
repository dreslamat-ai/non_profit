# Copyright (c) 2026, Horizon Smart Systems
"""تقرير المتبرعين — كل الأرقام معدودة من التبرعات المسجلة لا مقدَّرة."""
import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	conditions, values = [], {}
	if filters.get("from_date"):
		conditions.append("d.date >= %(from_date)s")
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("d.date <= %(to_date)s")
		values["to_date"] = filters["to_date"]
	if filters.get("donation_campaign"):
		conditions.append("d.donation_campaign = %(donation_campaign)s")
		values["donation_campaign"] = filters["donation_campaign"]
	where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

	rows = frappe.db.sql(
		f"""SELECT d.donor, dn.donor_name, dn.donor_type,
		           COUNT(*) AS donations_count,
		           SUM(d.amount) AS total_amount,
		           MIN(d.date) AS first_donation,
		           MAX(d.date) AS last_donation,
		           GROUP_CONCAT(DISTINCT d.donation_campaign SEPARATOR "، ") AS campaigns
		    FROM `tabDonation` d
		    LEFT JOIN `tabDonor` dn ON dn.name = d.donor
		    {where}
		    GROUP BY d.donor
		    ORDER BY total_amount DESC""",
		values, as_dict=True)

	columns = [
		{"fieldname": "donor", "label": _("Donor"), "fieldtype": "Link", "options": "Donor", "width": 200},
		{"fieldname": "donor_name", "label": _("Donor Name"), "fieldtype": "Data", "width": 180},
		{"fieldname": "donor_type", "label": _("Donor Type"), "fieldtype": "Link", "options": "Donor Type", "width": 110},
		{"fieldname": "donations_count", "label": _("Donations Count"), "fieldtype": "Int", "width": 110},
		{"fieldname": "total_amount", "label": _("Total Donated"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "first_donation", "label": _("First Donation"), "fieldtype": "Date", "width": 110},
		{"fieldname": "last_donation", "label": _("Last Donation"), "fieldtype": "Date", "width": 110},
		{"fieldname": "campaigns", "label": _("Campaigns"), "fieldtype": "Data", "width": 220},
	]
	return columns, rows
