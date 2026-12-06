# ATELIER // STUDIO

Production-oriented Indian e-commerce storefront with a FastAPI backend, SQLAlchemy models, MySQL support, INR-only checkout calculations, JWT auth, Razorpay/Stripe integrations, and an automatic local sandbox fallback.

## Windows PowerShell setup

1. Install Python 3.11+, MySQL 8+, and create the database:

```powershell
mysql -u root -p -e "CREATE DATABASE atelier_ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
cd .\atelier-ecommerce\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

2. Edit `.env` with your MySQL password. The fallback SQLite database is used if `DATABASE_URL` is omitted. Seed the catalog and demo customer:

```powershell
python seed.py
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Demo login is `aarav.sharma@atelier.in` / `Atelier@123`.

## UPI checkout

Checkout asks the signed-in customer to enter delivery city, state, address, PIN code, and phone. These fields are blank on every checkout; the state selector is limited to states accepted by the API. The mobile field begins with `+91 ` and requires ten digits after the country code.

After the customer continues, checkout displays the supplied merchant QR image (`frontend/upi-qr.jpg`), the configured UPI ID, the exact backend-calculated order total in INR, and one Continue button. After the customer confirms they paid, the backend records the order as `PAID (UPI QR)`, clears the cart, and the screen displays Payment complete The QR is a fixed merchant QR: the amount is displayed beside it, not embedded in the QR. The customer confirmation is manual and does not verify bank settlement. Merchant settings are in `backend/.env` (`UPI_ID` and `UPI_PAYEE_NAME`; see `backend/.env.example`).

Sign-in is intentionally cleared at every page load, including refresh. Auth data is removed from persistent storage; the cart remains in `localStorage`.

If port 8000 is already occupied by another process, start the backend on 8001 and open http://127.0.0.1:8001. The frontend and API must be served from the same FastAPI process so the backend schema and checkout are in sync.

## Deploy on Render with Docker

This repository now has a root-level `Dockerfile`, which is where Render looks by default when the service runtime is Docker. In Render, create or update a **Web Service**, select **Docker**, leave **Root Directory** empty (repository root), and set **Dockerfile Path** to `./Dockerfile`. Leave the Docker command unset so the image starts Uvicorn using Render's `PORT` environment variable.

The container runs `python seed.py` before starting Uvicorn, so a new database receives the catalog, promo codes, and demo login. Seeding is idempotent and does not replenish existing product stock.

Set `UPI_ID` and `UPI_PAYEE_NAME` in the Render environment variables if you want to override the defaults. Configure `DATABASE_URL` to a reachable MySQL database for persistent catalog and order data. Without `DATABASE_URL`, the app uses local SQLite; the container filesystem is ephemeral, so SQLite data should not be treated as durable on Render.

## Business rules

All displayed and persisted monetary values are integer INR. Discounted subtotal receives 18% GST; Karnataka shipments split GST into 9% CGST + 9% SGST, all other states use 18% IGST. Shipping is free at or above ₹4,999 after discount, otherwise ₹199. Valid promo codes are `WELCOME20` and `ATELIER10`.

## Catalog

`seed.py` seeds 16 products across `Electronics`, `Workspace`, `Apparel`, and `Lifestyle`, each with product-specific imagery, HSN codes, variants, and specs. Re-running `python seed.py` also syncs `image_url` on existing products.

