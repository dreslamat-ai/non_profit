# Copyright (c) 2026, Horizon Smart Systems
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class DonationCampaign(Document):
	def onload(self):
		"""المؤشرات أرقام معدودة لحظيًا من التبرعات — لا تُخزَّن نسخة فلا تكذب.
		«المتحصَّل» يعدّ المدفوع فقط (paid=1) — التعهدات غير المدفوعة
		(صفحة /donate تسجلها paid=0) لها مؤشر مستقل «قيد التحصيل»."""
		paid = frappe.db.sql(
			"""SELECT COALESCE(SUM(amount), 0), COUNT(DISTINCT donor)
			   FROM `tabDonation` WHERE donation_campaign = %s AND paid = 1""",
			self.name,
		)
		pledged = frappe.db.sql(
			"""SELECT COALESCE(SUM(amount), 0)
			   FROM `tabDonation` WHERE donation_campaign = %s AND paid = 0""",
			self.name,
		)
		collected, donors = (paid[0] if paid else (0, 0))
		self.set_onload("collected_amount", collected)
		self.set_onload("donor_count", donors)
		self.set_onload("pledged_amount", pledged[0][0] if pledged else 0)
