"""
BursaPay Simple Checkout Demo — SDK Variant (Flask)
====================================================
Uses the official `bursapay-sdk` PyPI package.

Usage:
    cp .env.example .env   # fill in your keys
    pip install -r requirements.txt
    python app.py          # or: flask run
"""
import os
import sys

from dotenv import load_dotenv

# Load .env before anything else so env vars are available for the startup guard
load_dotenv()

_missing = []
if not os.environ.get("BURSAPAY_SECRET_KEY"):
    _missing.append("BURSAPAY_SECRET_KEY")
if not os.environ.get("BURSAPAY_BASE_URL"):
    _missing.append("BURSAPAY_BASE_URL")

if _missing:
    for var in _missing:
        print(f"[BursaPay] ERROR: Required environment variable '{var}' is not set.")
    sys.exit(1)

from bursapay import BursaPay

bp = BursaPay(
    api_key=os.environ["BURSAPAY_SECRET_KEY"],
    base_url=os.environ["BURSAPAY_BASE_URL"],
)

from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)


_BASE_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>BursaPay Demo — Simple Checkout</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f5f7fa; color: #1a202c; margin: 0; padding: 2rem;
    }
    .card {
      background: #fff; border-radius: 12px; padding: 2rem;
      max-width: 480px; margin: 2rem auto;
      box-shadow: 0 2px 12px rgba(0,0,0,.08);
    }
    h1 { font-size: 1.5rem; margin-bottom: 1.25rem; }
    label { display: block; font-size: .875rem; font-weight: 600; margin-bottom: .25rem; }
    input {
      width: 100%; padding: .6rem .9rem; border: 1px solid #cbd5e0;
      border-radius: 8px; font-size: 1rem; margin-bottom: 1rem;
    }
    button {
      width: 100%; padding: .75rem; border: none; border-radius: 8px;
      background: #4f46e5; color: #fff; font-size: 1rem; font-weight: 600;
      cursor: pointer;
    }
    button:hover { background: #4338ca; }
    .badge { display: inline-block; padding: .2rem .6rem; border-radius: 9999px; font-size: .75rem; font-weight: 700; }
    .badge-success { background: #d1fae5; color: #065f46; }
    .badge-error   { background: #fee2e2; color: #991b1b; }
    .detail-row { display: flex; justify-content: space-between; padding: .5rem 0; border-bottom: 1px solid #f0f0f0; font-size: .9rem; }
    .detail-row:last-child { border-bottom: none; }
    .back-link { display: block; text-align: center; margin-top: 1.25rem; color: #4f46e5; text-decoration: none; font-size: .875rem; }
    .error-box { background: #fff5f5; border: 1px solid #feb2b2; border-radius: 8px; padding: 1rem; color: #c53030; margin-bottom: 1rem; font-size: .9rem; }
  </style>
</head>
<body>
  {% block content %}{% endblock %}
</body>
</html>
"""

_INDEX_HTML = _BASE_HTML.replace(
    "{% block content %}{% endblock %}",
    """
  <div class="card">
    <h1>🛒 BursaPay Checkout</h1>
    {% if error %}
    <div class="error-box">{{ error }}</div>
    {% endif %}
    <form action="/checkout" method="POST">
      <label for="amount">Amount (NGN)</label>
      <input type="number" id="amount" name="amount" min="1" step="any"
             placeholder="e.g. 5000" required>

      <label for="email">Email address</label>
      <input type="email" id="email" name="email"
             placeholder="customer@example.com" required>

      <button type="submit">Pay Now</button>
    </form>
  </div>
""",
)

_CALLBACK_HTML = _BASE_HTML.replace(
    "{% block content %}{% endblock %}",
    """
  <div class="card">
    <h1>Payment Status</h1>
    <div class="detail-row">
      <span>Reference</span>
      <strong>{{ reference }}</strong>
    </div>
    <div class="detail-row">
      <span>Status</span>
      <span class="badge {{ 'badge-success' if status == 'success' else 'badge-error' }}">
        {{ status | upper }}
      </span>
    </div>
    {% if amount %}
    <div class="detail-row">
      <span>Amount</span>
      <strong>{{ amount }}</strong>
    </div>
    {% endif %}
    {% if paid_at %}
    <div class="detail-row">
      <span>Paid at</span>
      <span>{{ paid_at }}</span>
    </div>
    {% endif %}
    {% if error %}
    <div class="error-box" style="margin-top:1rem;">{{ error }}</div>
    {% endif %}
    <a href="/" class="back-link">← Back to checkout</a>
  </div>
""",
)


@app.route("/", methods=["GET"])
def index():
    return render_template_string(_INDEX_HTML, error=None)


@app.route("/checkout", methods=["POST"])
def checkout():
    amount_raw = request.form.get("amount", "").strip()
    email = request.form.get("email", "").strip()

    if not amount_raw or not email:
        return render_template_string(_INDEX_HTML, error="Amount and email are required."), 400

    try:
        amount = float(amount_raw)
    except ValueError:
        return render_template_string(_INDEX_HTML, error="Amount must be a valid number."), 400

    callback_url = url_for("callback", _external=True)

    try:
        result = bp.payments.initialize(
            amount=amount,
            email=email,
            callback_url=callback_url,
        )
    except Exception as exc:
        error_msg = f"Payment initialization failed: {exc}"
        return render_template_string(_INDEX_HTML, error=error_msg), 502

    # BursaPay wraps the payload in a nested `data` key: { "success": true, "data": {...} }
    payment = result.get("data", result)
    authorization_url = payment.get("authorization_url")
    if not authorization_url:
        return render_template_string(
            _INDEX_HTML,
            error="No authorization_url returned by the API. Check your credentials.",
        ), 502

    print(f"[BursaPay] Payment initialized: {payment.get('reference')} | "
          f"Redirecting to: {authorization_url}")

    return redirect(authorization_url)


@app.route("/callback", methods=["GET"])
def callback():
    reference = request.args.get("reference", "").strip()

    if not reference:
        return render_template_string(
            _CALLBACK_HTML,
            reference="—",
            status="unknown",
            amount=None,
            paid_at=None,
            error="No reference provided in the callback URL.",
        ), 400

    try:
        result = bp.payments.verify(reference)
    except Exception as exc:
        return render_template_string(
            _CALLBACK_HTML,
            reference=reference,
            status="error",
            amount=None,
            paid_at=None,
            error=f"Verification failed: {exc}",
        ), 502

    # BursaPay wraps the payload in a nested `data` key: { "success": true, "data": {...} }
    payment = result.get("data", result)
    status = payment.get("status", "unknown")

    if status == "success":
        print(f"[BursaPay] Payment verified: {payment.get('reference')} | "
              f"Status: {payment.get('status')}")

    return render_template_string(
        _CALLBACK_HTML,
        reference=payment.get("reference", reference),
        status=status,
        amount=payment.get("amount"),
        paid_at=payment.get("paid_at"),
        error=None,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
