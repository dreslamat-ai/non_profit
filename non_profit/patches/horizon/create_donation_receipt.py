"""إيصال تبرع بهوية Horizon — يُنشأ/يُحدَّث مع كل migrate (idempotent):
النموذج جزء من التطبيق لا إعداد يدوي يُنسى على موقع جديد."""
import frappe

HTML = """
<div style="font-family: Cairo, Tahoma, sans-serif; color: #221f1f; max-width: 700px; margin: auto">
  <div style="background: #1D2D44; color: #fff; border-radius: 14px; padding: 22px 26px; display: flex; justify-content: space-between; align-items: center">
    <div>
      <div style="font-size: 22px; font-weight: 800">إيصال تبرع</div>
      <div style="font-size: 12px; opacity: .8">{{ doc.company }}</div>
    </div>
    {% set logo = frappe.db.get_single_value("Website Settings", "app_logo") %}
    {% if logo %}<img src="{{ logo }}" style="height: 46px; background: #fff; border-radius: 10px; padding: 5px 10px">{% endif %}
  </div>

  <table style="width: 100%; border-collapse: collapse; margin-top: 18px; font-size: 14px">
    <tr>
      <td style="padding: 9px 12px; background: #F7F8F6; font-weight: 700; width: 30%">رقم الإيصال</td>
      <td style="padding: 9px 12px; border-bottom: 1px solid #E3E5E0">{{ doc.name }}</td>
    </tr>
    <tr>
      <td style="padding: 9px 12px; background: #F7F8F6; font-weight: 700">التاريخ</td>
      <td style="padding: 9px 12px; border-bottom: 1px solid #E3E5E0">{{ frappe.utils.formatdate(doc.date, "dd-MM-yyyy") }}</td>
    </tr>
    <tr>
      <td style="padding: 9px 12px; background: #F7F8F6; font-weight: 700">المتبرع الكريم</td>
      <td style="padding: 9px 12px; border-bottom: 1px solid #E3E5E0">{{ frappe.db.get_value("Donor", doc.donor, "donor_name") or doc.donor }}</td>
    </tr>
    {% if doc.donation_campaign %}
    <tr>
      <td style="padding: 9px 12px; background: #F7F8F6; font-weight: 700">الحملة</td>
      <td style="padding: 9px 12px; border-bottom: 1px solid #E3E5E0">{{ doc.donation_campaign }}</td>
    </tr>
    {% endif %}
    <tr>
      <td style="padding: 9px 12px; background: #F7F8F6; font-weight: 700">طريقة الدفع</td>
      <td style="padding: 9px 12px; border-bottom: 1px solid #E3E5E0">{{ _(doc.mode_of_payment) if doc.mode_of_payment else "—" }}</td>
    </tr>
  </table>

  <div style="margin-top: 18px; background: #EEF4FB; border: 1.5px solid #5083BC; border-radius: 14px; padding: 16px 22px; display: flex; justify-content: space-between; align-items: center">
    <div>
      <div style="font-size: 12.5px; color: #3D5170; font-weight: 700">مبلغ التبرع</div>
      <div style="font-size: 28px; font-weight: 900; color: #1D2D44">{{ frappe.utils.fmt_money(doc.amount, currency=frappe.db.get_value("Company", doc.company, "default_currency")) }}</div>
      <div style="font-size: 12px; color: #4A5361">{{ frappe.utils.money_in_words(doc.amount, frappe.db.get_value("Company", doc.company, "default_currency")) }}</div>
    </div>
    <img src="{{ donation_receipt_qr(doc) }}" style="width: 110px; height: 110px">
  </div>

  <div style="margin-top: 20px; text-align: center; color: #4A5361; font-size: 13px; line-height: 1.9">
    جزاكم الله خيرًا وبارك في عطائكم 🌿<br>
    <span style="font-size: 11.5px">هذا الإيصال مولَّد إلكترونيًا من نظام {{ doc.company }} ولا يحتاج توقيعًا.</span>
  </div>
</div>
"""


def execute():
	name = "إيصال تبرع"
	if frappe.db.exists("Print Format", name):
		pf = frappe.get_doc("Print Format", name)
	else:
		pf = frappe.new_doc("Print Format")
		pf.name = name
	pf.update({
		"doc_type": "Donation",
		"module": "Non Profit",
		"print_format_type": "Jinja",
		"standard": "No",
		"custom_format": 1,
		"html": HTML,
		"pdf_generator": "chrome",
		"disabled": 0,
	})
	pf.save(ignore_permissions=True)

	# الافتراضي للتبرع — نفس نمط property setter بتاع الفواتير
	frappe.make_property_setter({
		"doctype": "Donation", "doctype_or_field": "DocType",
		"property": "default_print_format", "value": name, "property_type": "Data",
	}, ignore_validate=True)
	frappe.db.commit()
