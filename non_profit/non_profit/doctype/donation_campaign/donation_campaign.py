# Copyright (c) 2026, Horizon Smart Systems
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class DonationCampaign(Document):
	def onload(self):
		"""المتحصَّل وعدد المتبرعين أرقام معدودة من التبرعات الفعلية —
		لا تُخزَّن نسخة منها فلا تكذب أبدًا."""
		totals = frappe.db.sql(
			"""SELECT COALESCE(SUM(amount), 0), COUNT(DISTINCT donor)
			   FROM `tabDonation` WHERE donation_campaign = %s""",
			self.name,
		)
		collected, donors = (totals[0] if totals else (0, 0))
		self.set_onload("collected_amount", collected)
		self.set_onload("donor_count", donors)
