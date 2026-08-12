# Simple Checkout (Python/Flask)

Minimal Flask application demonstrating the two-step BursaPay payment flow: initialize a payment
and verify it after the user returns from the authorization page. The entire core flow fits in under
50 lines, making this the ideal starting point for any Python developer integrating BursaPay.

---

## Prerequisites

- Python 3.10+
- pip

---

## Setup

```bash
# 1. Copy environment variables
cp .env.example .env

# 2. Fill in your secret key
#    Open .env and set BURSAPAY_SECRET_KEY to your test key from the BursaPay dashboard

# 3. Install dependencies (SDK variant)
cd sdk
pip install -r requirements.txt

# — or — install dependencies (API variant)
cd api
pip install -r requirements.txt

# 4. Run the app
python app.py
# or
flask run
```

---

## API Endpoints Exercised

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/payments/initialize/` | Initialize a new payment and receive an `authorization_url` |
| `POST` | `/api/v1/payments/verify/` | Verify a payment using its `reference` after the user returns |

---

## Demo Routes

| Route | Description |
|-------|-------------|
| `GET /` | Checkout form (amount + email fields) |
| `POST /checkout` | Initializes payment and redirects to BursaPay authorization page |
| `GET /callback` | Verifies payment reference and displays payment status |

---

## Language / Framework

`python` · `flask`

---

## Testing Locally

Make sure the BursaPay Django dev server is running on port 8000 before starting the demo.

```bash
# Set environment variables
export BURSAPAY_BASE_URL=https://api.bursapay.com/api/v1
export BURSAPAY_SECRET_KEY=sk_test_your_key_here

# Run the demo
python app.py
```

Then open **http://localhost:5000** in your browser.

1. Enter an amount (e.g. `5000`) and an email address.
2. Click **Pay Now** — you will be redirected to the BursaPay authorization page served locally.
3. Complete the payment on the local checkout page.
4. You will be redirected back to `http://localhost:5000/callback?reference=BP-...`
5. The demo verifies the payment and displays the final status.

To test error handling, stop the local server and submit the form — the demo will display an error
rather than redirecting.
