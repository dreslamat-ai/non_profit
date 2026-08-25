import frappe


def get_context(context):
	context.no_cache = 1
	context.company = frappe.db.get_single_value("Global Defaults", "default_company") or ""
	context.logo = frappe.db.get_single_value("Website Settings", "app_logo") or ""
	from non_profit.horizon.public_donate import active_campaigns
	context.campaigns = active_campaigns()
	return context
