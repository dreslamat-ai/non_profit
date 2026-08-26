"""إرسال إيصال التبرع للمتبرع بريديًا فور تأكيد السداد.

- مرة واحدة تلقائيًا: حقل receipt_emailed_on على التبرع هو الحارس،
  والإعادة زر يدوي صريح لا غير (بريد اتصحح، رسالة ضاعت...).
- التبرعات هنا تُدار مسودات (أمين الصندوق يعلّم «مدفوع» بلا اعتماد)،
  فالربط على الحفظ بحالتيه (on_update + on_update_after_submit) لا
  الاعتماد وحده. مسار بوابات الدفع (on_payment_authorized) يكتب paid
  بـdb_set فلا يمر من هنا — يُوصل يوم تتفعل بوابة دفع فعلًا.
- الإرسال متزامن وقت الحفظ (frappe.sendmail يطابر ولا يتصل بالشبكة)
  فلا سباق بين حفظتين متتاليتين على الحارس.
"""
import frappe
from frappe.utils import fmt_money, now_datetime, validate_email_address

RECEIPT_PRINT_FORMAT = "إيصال تبرع"


def on_donation_change(doc, method=None):
	"""hook على حفظ التبرع — يرسل الإيصال أول ما يتعلم مدفوعًا.

	فشل الإرسال (بريد صادر غير متظبط مثلًا) لا يُسقط حفظ التبرع —
	تحذير ظاهر وسجل خطأ، والزر اليدوي يبقى متاحًا بعد الإصلاح."""
	if not doc.paid or doc.receipt_emailed_on:
		return
	email = _recipient(doc)
	if not email:
		return
	try:
		_send(doc, email)
	except Exception:
		frappe.log_error(title="فشل إرسال إيصال التبرع", message=frappe.get_traceback())
		frappe.msgprint(
			"اتسجل السداد لكن الإيصال ماتبعتش بالبريد — راجع إعداد البريد الصادر ثم استعمل زر «إرسال الإيصال بالبريد».",
			indicator="orange", title="الإيصال لم يُرسل")


def _recipient(doc):
	"""بريد المتبرع: من التبرع نفسه وإلا فمن سجل المتبرع — أو لا شيء."""
	email = (doc.email or "").strip() or (
		frappe.db.get_value("Donor", doc.donor, "email") or "").strip()
	if not email:
		return None
	try:
		validate_email_address(email, throw=True)
	except Exception:
		return None
	return email


def _send(doc, email):
	currency = frappe.get_cached_value("Company", doc.company, "default_currency") if doc.company else None
	amount = fmt_money(doc.amount, currency=currency)
	campaign = f"<br>الحملة: {doc.donation_campaign}" if doc.donation_campaign else ""
	frappe.sendmail(
		recipients=[email],
		subject=f"إيصال تبرعكم — {doc.company or 'شكرًا لعطائكم'}",
		message=f"""<div dir="rtl" style="font-family: Tahoma, 'Segoe UI', sans-serif; color: #1D2D44; line-height: 1.9; font-size: 14px">
<p>الأخ الكريم/ {doc.donor_name or ''}،</p>
<p>وصل تبرعكم الكريم بمبلغ <b>{amount}</b>{campaign}، وتجدون الإيصال الرسمي مرفقًا بهذه الرسالة.</p>
<p>جزاكم الله خيرًا وجعل ما قدمتم في ميزان حسناتكم.</p>
<p style="color: #6b7280; font-size: 12.5px">{doc.company or ''}</p>
</div>""",
		attachments=[{
			"print_format_attachment": 1,
			"doctype": doc.doctype,
			"name": doc.name,
			"print_format": RECEIPT_PRINT_FORMAT,
			"lang": "ar",
		}],
		reference_doctype=doc.doctype,
		reference_name=doc.name,
	)
	doc.db_set("receipt_emailed_on", now_datetime(), update_modified=False)


@frappe.whitelist()
def resend_receipt(donation: str):
	"""إعادة إرسال يدوية من زر على التبرع — تتخطى حارس المرة الواحدة عمدًا."""
	doc = frappe.get_doc("Donation", donation)
	doc.check_permission("email")
	if not doc.paid:
		frappe.throw("التبرع غير مدفوع بعد — الإيصال يُرسل بعد تأكيد السداد.")
	email = _recipient(doc)
	if not email:
		frappe.throw("لا بريد إلكتروني صالح للمتبرع — اكتبه في التبرع أو في سجل المتبرع.")
	_send(doc, email)
	return {"email": email}
