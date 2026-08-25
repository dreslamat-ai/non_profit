"""أدوات إيصال التبرع بهوية Horizon — QR تحقق بسيط بمحتوى لاتيني عمدًا:
pyqrcode يقع في ترميز العربي (latin-1)، والقيمة مرجعية تُقرأ بأي قارئ."""
import base64
import io

import pyqrcode


def donation_receipt_qr(donation) -> str:
	"""data-uri PNG لـQR الإيصال — تستدعى من نموذج الطباعة (jinja hooks)."""
	data = "HORIZON DONATION|%s|AMOUNT:%s|DATE:%s" % (
		donation.get("name"), donation.get("amount"), donation.get("date"))
	qr = pyqrcode.create(data)
	buf = io.BytesIO()
	qr.png(buf, scale=4)
	return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
