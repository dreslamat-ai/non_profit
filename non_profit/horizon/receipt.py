"""أدوات إيصال التبرع بهوية Horizon — QR تحقق بسيط يحمل مرجع الإيصال
والمبلغ والتاريخ (نص مقروء لأي قارئ QR، لا رابط يعتمد على خدمة خارجية)."""
import base64
import io

import pyqrcode


def donation_receipt_qr(donation) -> str:
	"""data-uri PNG لـQR الإيصال — تستدعى من نموذج الطباعة (jinja hooks)."""
	data = "إيصال تبرع | %s | المبلغ: %s | التاريخ: %s" % (
		donation.get("name"), donation.get("amount"), donation.get("date"))
	qr = pyqrcode.create(data)
	buf = io.BytesIO()
	qr.png(buf, scale=4)
	return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
