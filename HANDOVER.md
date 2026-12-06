# ATELIER // STUDIO — Handover

## Status

The storefront and FastAPI backend are implemented under `atelier-ecommerce/`. Current checkout, delivery form, payment confirmation, and page-load sign-out behavior are summarized below. UPI confirmation is manual and does not verify bank settlement; review the production security notes before deployment.

## Original request

Build a complete Indian INR-only full-stack e-commerce storefront named **ATELIER // STUDIO** with:

- FastAPI + SQLAlchemy + MySQL/PyMySQL backend
- JWT authentication using `python-jose` and `passlib[bcrypt]`
- Razorpay INR test integration, Stripe INR test-mode option, and local sandbox fallback
- 8 specified products, Indian demo profile, promos `WELCOME20` and `ATELIER10`
- 18% GST on discounted subtotal, Karnataka CGST/SGST split, other-state IGST
- Free shipping at/above ₹4,999, otherwise ₹199
- Vanilla HTML/Tailwind CDN/JavaScript frontend with product filtering, search, sorting, quick view, bag drawer, auth, checkout, order history, and printable GST invoice
- Windows setup documentation and backend-mounted frontend

## Files created

### Backend

- `atelier-ecommerce/backend/main.py` — FastAPI application, CORS, static frontend mounting, auth routes, catalog, promos, checkout, payment verification, orders, and GST invoice endpoints.
- `atelier-ecommerce/backend/database.py` — SQLAlchemy engine/session dependency. Uses `DATABASE_URL`; falls back to local SQLite when unset so the demo can boot without MySQL.
- `atelier-ecommerce/backend/models.py` — ORM tables: `User`, `Product`, `PromoCode`, `Order`, and `OrderItem`.
- `atelier-ecommerce/backend/schemas.py` — Pydantic v2 request/response models and Indian state/PIN/phone/GSTIN validation.
- `atelier-ecommerce/backend/auth.py` — bcrypt hashing, JWT creation, and current-user dependency.
- `atelier-ecommerce/backend/payments.py` - Razorpay order creation/signature verification, UPI QR order IDs, and merchant UPI configuration.
- `atelier-ecommerce/backend/seed.py` — idempotent catalog/promo/demo-user seeding.
- `atelier-ecommerce/backend/requirements.txt` — pinned runtime dependencies requested by the user.
- `atelier-ecommerce/backend/.env.example` - UPI merchant configuration plus optional database and Razorpay settings.
- `Dockerfile` - root-level Render Docker build for the nested FastAPI backend; listens on Render's `PORT`.
- `.dockerignore` - excludes local credentials, databases, caches, virtual environments, and Git metadata from the Docker build context.

### Frontend

- `atelier-ecommerce/frontend/index.html` — responsive storefront shell, sticky navigation, product grid, bag/auth/checkout/orders/invoice modals, Tailwind CDN, Razorpay Checkout script.
- `atelier-ecommerce/frontend/app.js` - frontend state, API integration, INR formatting, product discovery, cart, promo validation, authentication, simple UPI QR checkout, order history, and print invoice flow.
- `atelier-ecommerce/frontend/styles.css` — minimal custom styling, hover effects, scrollbar-friendly layout, and print rules.

### Documentation

- `atelier-ecommerce/README.md` - Windows PowerShell setup, MySQL database creation, virtual environment, seeding, server start, UPI configuration, and business rules.

## Validation already performed

- Render's build error was caused by selecting the Docker runtime when the repository had no root `Dockerfile`. A root Dockerfile has now been added; Render should use repository root as Root Directory and `./Dockerfile` as Dockerfile Path. The image starts Uvicorn on `0.0.0.0:$PORT`.
- The container seeds the catalog, promos, and demo account via idempotent `python seed.py` before starting Uvicorn. This addresses blank catalog/demo-login behavior on a fresh database.
- Configure `UPI_ID`, `UPI_PAYEE_NAME`, and a persistent MySQL `DATABASE_URL` in Render. The fallback SQLite database resides inside the container and is not durable across container replacements.

- `python -m compileall -q .` completed successfully for the backend.
- `atelier-ecommerce/backend/seed.py` was updated with product-specific Unsplash imagery for all 10 existing products and 6 new products (16 total: `Anodized Aluminum Laptop Stand`, `Stoneware Espresso Cup Set`, `GaN 65W Dual-Port Wall Charger`, `Organic Cotton Heavyweight Tee`, `Merino Wool Felt Desk Mat`, and `Polarized Acetate Sunglasses`). Re-running `seed.py` also updates `image_url` on existing rows.
- UPI checkout displays the supplied fixed merchant QR (`frontend/upi-qr.jpg`), configured UPI ID, exact backend-calculated order total, and one Continue button.
  - Merchant settings are `UPI_ID` and `UPI_PAYEE_NAME` in `backend/payments.py`; override them in `backend/.env` using `backend/.env.example`.
  - The amount is displayed beside the fixed QR and is not encoded in it. The Continue action records the customer's manual confirmation as `PAID (UPI QR)`, clears the cart, and shows Payment complete It does not verify bank settlement.
- Delivery city, state, address, PIN code, and phone inputs are blank on checkout. The state selector matches the backend accepted state list. Phone starts with `+91 ` and validates ten following digits.
- Frontend checkout click and submit handlers are rebound after the simplified UPI handlers load. The app.js query string is versioned to avoid stale browser assets.
- Authentication is cleared on every page load, including refresh. Cart remains in `localStorage`; auth is not persisted across page loads.
- The old server on port 8000 served an outdated API schema and could not be stopped due to process permissions. The updated app was started and its OpenAPI schema, JavaScript asset, and QR endpoint were confirmed at `http://127.0.0.1:8001`.
- Final checkout was not completed end-to-end in a browser. `node --check frontend/app.js` passed; the updated server schema accepts `upi_qr`, and frontend/QR endpoints responded successfully.

## Important workspace state

- Existing files outside the new app were preserved: `atelier_india_storefront.html` and `website_description_and_hosting_guide.txt`.
- `.vscode/` is workspace-specific and is intentionally excluded from the Git push.
- Local database files, environment files, Python caches, and virtual environments are ignored by `.gitignore`.
- The Python skill file exposed by the client catalog could not be read because the advertised path was inaccessible/missing. The implementation continued with direct validation.

## Known gotchas and likely follow-up fixes

1. **Dependency install status is unknown.** Re-run `C:/Users/User/anaconda3/envs/tokenlab/python.exe -m pip install -r requirements.txt` or use the project `.venv` described in the README, then verify `import fastapi, sqlalchemy, passlib, jose`.
2. **Seed/import test is pending.** From `atelier-ecommerce/backend`, run `python seed.py` and verify the demo login and product count. With no `.env`, SQLite fallback should create `atelier_dev.db` in the backend directory.
3. **MySQL startup needs explicit testing.** Copy `.env.example` to `.env`, set a real MySQL password/database URL, then run the seed script against MySQL.
4. **Frontend image data is intentionally minimal.** All seeded products currently use the same Unsplash fallback image URL. Replace with product-specific images before production launch.
5. **UPI confirmation is self-attested.** Continue records `PAID (UPI QR)` after the customer clicks it. There is no settlement check, webhook, or dynamic amount encoded in the supplied static QR.
6. **Promo state is simplified in the frontend.** Any applied promo is sent as `WELCOME20`, even if the user entered `ATELIER10`; the backend still validates the received code. Fix frontend state to retain the exact validated code before production use.
7. **Razorpay failure handling needs polish.** The current frontend resolves the Razorpay promise on modal dismissal and then proceeds to sandbox-style verification only when no live Razorpay flow is active. Test success, failure, and dismissal explicitly.
8. **Order number collision handling is not implemented.** `ORD-IN-####` generation is adequate for demo use but should retry on unique constraint collisions or use a stronger sequence for production.
9. **Stock transaction behavior needs review.** Checkout uses `with_for_update()` but database locking semantics differ between SQLite and MySQL. Payment verification is the final stock deduction point; add a robust reservation/expiry strategy for real traffic.
10. **GST rounding and tax invoice presentation need business review.** Current code rounds total GST and splits Karnataka GST in half. Confirm the desired invoice rounding policy with the business/accounting owner.
11. **Security hardening remains.** Replace the dev JWT fallback secret, restrict CORS to the deployed origin, add rate limiting, CSRF strategy where applicable, webhook verification, structured logging, and production secret management.
12. **Pydantic/API compatibility should be tested.** The code targets Pydantic v2 and SQLAlchemy 2.x as pinned. Run the full API smoke test after installation to catch runtime-only issues.

## Exact next steps

1. Inspect `git status`, `.vscode/`, and generated `backend/__pycache__/`; add an appropriate `.gitignore` if desired.
2. Finish or repeat dependency installation in a project-local virtual environment.
3. Run `python seed.py` and confirm it creates the catalog, promos, and Aarav Sharma.
4. Start Uvicorn with `python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000`.
5. Smoke test:
   - `GET /api/products`
   - `POST /api/auth/demo-login`
   - `POST /api/promos/validate` for both valid codes and an invalid code
   - create a sandbox checkout with a cart item
   - verify with `sandbox_success`
   - confirm stock deduction, `/api/orders`, and invoice JSON
6. Open `http://127.0.0.1:8000` (or 8001 if 8000 is occupied by a stale process) and test responsive layout, search, categories, sorting, quick view, quantity controls, promo, sign-in, blank delivery fields, UPI QR display, payment confirmation, orders, and invoice.
7. Fix the known frontend promo-code bug and improve Stripe Elements/live Razorpay error handling.
8. Add automated tests for pricing/GST/shipping, auth, promo validation, stock deduction, and payment signature verification.
9. Review production security, seller GSTIN, catalog imagery, legal pages, email/order notifications, and deployment configuration before calling the app production-ready.

## Canonical commands

```powershell
cd D:\Project\E_COM_PAY\atelier-ecommerce\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python seed.py
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

