"""صفحة التبرع العامة — تسجيل تعهد تبرع من زائر بلا دخول.

نموذج تهديد endpoint مفتوح للضيوف:
- حد معدل بالـIP (١٠/ساعة عبر كاش فرابي) — نفس فلسفة تسجيل المنصة.
- كل حقل مقصوص الطول قبل قاعدة البيانات.
- حقل فخ (honeypot) مخفي — البوتات تملؤه فتُرفض بصمت.
- المتبرع يُعاد استخدامه بالبريد — لا تكديس صفوف مكررة.
- التبرع يُسجَّل غير مدفوع (paid=0) — التحصيل يؤكده أمين الصندوق.
"""
import frappe
from frappe.utils import validate_email_address


def _rate_limit(key: str, limit: int, window: int = 3600):
	cache_key = f"np-donate:{key}"
	count = frappe.cache.get_value(cache_key) or 0
	if int(count) >= limit:
		frappe.throw("محاولات كثيرة — جرب بعد شوية.", frappe.TooManyRequestsError)
	frappe.cache.set_value(cache_key, int(count) + 1, expires_in_sec=window)


def _clip(v, n):
	return (str(v or "").strip())[:n]


@frappe.whitelist(allow_guest=True)
def submit_donation(donor_name: str, email: str, amount: float,
                    phone: str = "", donation_campaign: str = "", website: str = ""):
	# حقل الفخ: زائر حقيقي لا يراه — امتلاؤه = بوت، رد نجاح صامت بلا تسجيل
	if website:
		return {"ok": True}

	_rate_limit(frappe.local.request_ip or "?", limit=10)

	donor_name = _clip(donor_name, 140)
	email = _clip(email, 140).lower()
	if not donor_name:
		frappe.throw("اكتب اسمك الكريم.")
	if not email or not validate_email_address(email):
		frappe.throw("اكتب بريدًا إلكترونيًا صحيحًا.")
	try:
		amount = float(amount or 0)
	except (TypeError, ValueError):
		amount = 0
	if amount <= 0 or amount > 10_000_000:
		frappe.throw("اكتب مبلغًا صحيحًا.")
	if donation_campaign and not frappe.db.exists(
			"Donation Campaign", {"name": donation_campaign, "disabled": 0}):
		donation_campaign = ""

	donor = frappe.db.get_value("Donor", {"email": email}, "name")
	if not donor:
		donor_type = (frappe.db.get_single_value("Non Profit Settings", "default_donor_type")
		              or frappe.db.get_value("Donor Type", {}, "name"))
		if not donor_type:
			donor_type = frappe.get_doc({"doctype": "Donor Type", "donor_type": "فرد"}).insert(
				ignore_permissions=True).name
		donor = frappe.get_doc({
			"doctype": "Donor", "donor_name": donor_name, "donor_type": donor_type,
			"email": email, "phone": _clip(phone, 30),
		}).insert(ignore_permissions=True).name

	don = frappe.get_doc({
		"doctype": "Donation", "donor": donor,
		"donation_campaign": donation_campaign or None,
		"date": frappe.utils.nowdate(), "amount": amount,
		"company": frappe.db.get_single_value("Global Defaults", "default_company"),
		"paid": 0,
	}).insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": True, "donation": don.name}


@frappe.whitelist(allow_guest=True)
def active_campaigns():
	"""الحملات النشطة بمتحصَّلها الفعلي (المدفوع فقط) — لصفحة التبرع العامة."""
	rows = frappe.get_all("Donation Campaign", filters={"disabled": 0},
	                      fields=["name", "goal_amount", "description"])
	for r in rows:
		r["collected"] = frappe.db.sql(
			"SELECT COALESCE(SUM(amount),0) FROM `tabDonation` WHERE donation_campaign=%s AND paid=1",
			r["name"])[0][0]
	return rows
