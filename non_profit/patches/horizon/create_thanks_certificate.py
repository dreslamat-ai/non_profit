"""شهادة شكر سنوية للمتبرع — نموذج طباعة على Donor يجمع تبرعات السنة
الحالية معدودة من السجلات (idempotent مع كل migrate)."""
import frappe

HTML = """
{% set year = frappe.utils.nowdate()[:4] %}
{% set totals = frappe.db.sql("SELECT COALESCE(SUM(amount),0), COUNT(*) FROM `tabDonation` WHERE donor=%s AND date BETWEEN %s AND %s", (doc.name, year + "-01-01", year + "-12-31")) %}
{% set total = totals[0][0] %}{% set cnt = totals[0][1] %}
{% set currency = frappe.db.get_value("Company", frappe.db.get_single_value("Global Defaults", "default_company"), "default_currency") or "SAR" %}
<div style="font-family: Cairo, Tahoma, sans-serif; color: #221f1f; max-width: 720px; margin: auto; text-align: center; border: 3px double #1D2D44; border-radius: 18px; padding: 40px 46px; position: relative">
  {% set logo = frappe.db.get_single_value("Website Settings", "app_logo") %}
  {% if logo %}<img src="{{ logo }}" style="height: 52px; margin-bottom: 14px">{% endif %}
  <div style="font-size: 15px; font-weight: 700; color: #5083BC; letter-spacing: 2px">شهادة شكر وتقدير</div>
  <div style="font-size: 30px; font-weight: 900; color: #1D2D44; margin-top: 10px">{{ doc.donor_name }}</div>
  <div style="width: 90px; height: 3px; background: #5083BC; margin: 16px auto; border-radius: 99px"></div>
  <p style="font-size: 15.5px; line-height: 2.2; color: #333; margin: 0">
    تتقدم <b>{{ frappe.db.get_single_value("Global Defaults", "default_company") }}</b> بخالص الشكر والتقدير
    لعطائكم الكريم خلال عام <b>{{ year }}</b>،
    {% if cnt %}
    الذي بلغ <b style="color:#1D2D44">{{ frappe.utils.fmt_money(total, currency=currency) }}</b>
    عبر <b>{{ cnt }}</b> {{ "تبرع" if cnt < 11 else "تبرعًا" }} —
    {% endif %}
    فجزاكم الله خيرًا وجعل ما قدمتم في ميزان حسناتكم.
  </p>
  <div style="margin-top: 30px; font-size: 13px; color: #4A5361">
    حُررت في {{ frappe.utils.formatdate(frappe.utils.nowdate(), "dd-MM-yyyy") }}
  </div>
  <div style="margin-top: 26px; display: flex; justify-content: space-between; font-size: 13px; font-weight: 700; color: #1D2D44">
    <div>الإدارة<br><br>________________</div>
    <div style="align-self: end; color: #9aa6bd; font-size: 11px">مولَّدة إلكترونيًا من نظام Horizon</div>
    <div>أمين الصندوق<br><br>________________</div>
  </div>
</div>
"""


def execute():
	name = "شهادة شكر سنوية"
	if frappe.db.exists("Print Format", name):
		pf = frappe.get_doc("Print Format", name)
	else:
		pf = frappe.new_doc("Print Format")
		pf.name = name
	pf.update({
		"doc_type": "Donor",
		"module": "Non Profit",
		"print_format_type": "Jinja",
		"standard": "No",
		"custom_format": 1,
		"html": HTML,
		"pdf_generator": "chrome",
		"disabled": 0,
	})
	pf.save(ignore_permissions=True)
	frappe.db.commit()
