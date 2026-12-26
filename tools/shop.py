"""Settings for the cart and checkout. Prices come from tools/build_pricing.py.

PAYPAL_LINKS: one PayPal payment link per tier, each a fixed price equal to that
tier's 50% deposit (Launch $175, Business $375, Storefront & Giving $625).
Create them in PayPal: Pay & Get Paid > Create Payment Links and Buttons, and set
the return page to https://woolph.marketing/checkout/thanks/

While a tier's link is empty, checkout still takes the order, and the customer is
told that a PayPal invoice for the deposit follows by email.
"""
PAYPAL_LINKS = {
    "launch": "https://www.paypal.com/ncp/payment/9EXVM92TPMPP8",
    "business": "https://www.paypal.com/ncp/payment/SSUFGTT86C2Q4",
    "storefront": "https://www.paypal.com/ncp/payment/M2AXPYCUFW3NY",
}

FORM_ENDPOINT = "https://formspree.io/f/mljrzjqk"
REFUND_POLICY = "Your deposit is fully refundable until work begins. Once work has started, it is non-refundable."
DEPOSIT_SHARE = 0.5  # 50% to start, 50% at launch

# Every link must be a PayPal payment link; anything else stops the build.
for _k, _v in PAYPAL_LINKS.items():
    if _v and not _v.startswith("https://www.paypal.com/ncp/payment/"):
        raise SystemExit(f"PAYPAL_LINKS[{_k!r}] is not a PayPal payment link: {_v}")

PAYPAL_LIVE = all(PAYPAL_LINKS.values())
