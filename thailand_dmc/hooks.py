app_name = "thailand_dmc"
app_title = "Thailand DMC"
app_publisher = "Thailand DMC"
app_description = "Thailand DMC CRM & Quotation Builder with Multi-Currency (USD/THB/INR) ROE"
app_email = "info@thailanddmc.example.com"
app_license = "mit"
app_version = "1.0.0"

# Installation hooks
after_install = "thailand_dmc.thailand_dmc.setup.seed_data.setup_sample_data"

# Document Events (extendable for ERPNext CRM Lead / Opportunity integration)
# doc_events = {}

# Jinja helpers for Print Formats
jinja = {
    "methods": [
        "thailand_dmc.thailand_dmc.doctype.dmc_currency_roe.dmc_currency_roe.convert_currency"
    ]
}
