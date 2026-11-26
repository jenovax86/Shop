# Shop

A REST API backend for a clothing store, built with Django and Django REST Framework. Shop provides product catalogs,
customer accounts, shopping carts, order checkout, discount coupons, and Zarinpal payment integration.

The API primarily follows **JSON:API** and includes interactive Swagger documentation. This repository contains the
backend application; a storefront frontend is not included.

## Table of Contents
- [Features](#features)
- [Getting Started](#getting-started)
- [Nginx](#nginx)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Usage Examples](#usage-examples)
- [Checkout and Payments](#checkout-and-payments)
- [Current Limitations](#current-limitations)
- [Contributing](#contributing)
- [License](#license)

## Features
- Authentication & Accounts: User registration, login, and session management.
- Role-Based Access: Separate permissions for customers and administrators.
- Product Catalog: Product listings, categories, images, and filtering.
- Cart & Checkout: Shopping cart management and order creation.
- Discounts & Coupons: Product discounts and customer coupons.
- Payment Integration: Online payments through Zarinpal.
- API Documentation: Interactive documentation for exploring and integrating the API.

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/jenovax86/Shop.git
cd Shop/backend
```
All commands below run from `backend/` unless stated otherwise.
### Configure the Environment
```bash
# Linux / macOS
cp .env.example .env
```
```powershell
# PowerShell
Copy-Item .env.example .env
```
Fill in `.env` using the [configuration reference](#configuration). Database settings and both token lifetimes are required for startup. Google OAuth, S3 uploads, and payments require their respective service credentials only when those features are used.

### Option 1: Docker Compose
**Prerequisites:** Docker with Compose support and a running Docker engine.
Set the following values in `.env`, replacing the example passwords:
```dotenv
MYSQL_HOST=db
MYSQL_PORT=3306
MYSQL_DB_NAME=shop
MYSQL_USER=shop_user
MYSQL_PASSWORD=replace-with-a-local-password
MYSQL_ROOT_PASSWORD=replace-with-a-different-root-password
ACCESS_TOKEN_LIFETIME=900
REFRESH_TOKEN_LIFETIME=7
```
Start the services:
```bash
docker compose up --build
```
Compose starts a MySQL service and waits for its healthcheck before running migrations and starting Django on port `8000`. Database files persist in the `mysql_data` volume. Initial database setup may take several minutes.

Open [Swagger UI](http://127.0.0.1:8000/api/docs/) to explore the API.

Useful commands:

```bash
docker compose logs -f backend
docker compose exec backend python manage.py createsuperuser
docker compose down
```

`docker compose down` preserves the database volume. The database service does not publish a host port in the supplied Compose configuration.
### Option 2: Local Development

**Prerequisites:**

- Python 3.11 or later.
- Poetry with support for the project's `pyproject.toml` and version 2.1 lock file.
- A running MySQL server with an existing database and application user.
- MySQL client development libraries and build tools if required to install `mysqlclient` on your platform.

Set `MYSQL_HOST` to your database address, such as `127.0.0.1`, and configure the remaining database variables for that server. Then run:

```bash
poetry install
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver 127.0.0.1:8000
```
Creating a superuser is optional and useful for testing administrator operations. The API recognizes accounts with `role=admin` or `is_superuser=True` as administrators. The Django admin site is not enabled in the current URL configuration.


## Nginx

An example reverse proxy configuration is provided in [backend/deploy/nginx/nginx.conf](backend/deploy/nginx/nginx.conf).

```text
Client -> Nginx (localhost:8080) -> Django (127.0.0.1:8000)
```

The supplied configuration:

- Listens on port `8080` for `localhost`.
- Proxies requests to the backend on `127.0.0.1:8000`.
- Forwards the host, client IP, proxy chain, and request scheme headers.
- Sets a maximum request body size of `20M`.

Run the backend first, then install and start Nginx separately. The example is a complete, standalone configuration containing `events` and `http` blocks; use it as the main configuration rather than placing it inside an existing `http` block or `conf.d` include. Adjust `include mime.types;` to the location of `mime.types` in your Nginx installation.

Validate and start it using an absolute configuration path:

```bash
nginx -t -c /absolute/path/to/Shop/backend/deploy/nginx/nginx.conf
nginx -c /absolute/path/to/Shop/backend/deploy/nginx/nginx.conf
```

Open [Swagger through Nginx](http://localhost:8080/api/docs/).

## Configuration

Django loads environment variables from `backend/.env`. Use the variable names below when completing the template:

| Variable | Purpose |
| --- | --- |
| `MYSQL_HOST` | MySQL hostname; `db` for Compose |
| `MYSQL_PORT` | MySQL port, usually `3306` |
| `MYSQL_DB_NAME` | Application database name |
| `MYSQL_USER` | Application database user |
| `MYSQL_PASSWORD` | Application database password |
| `MYSQL_ROOT_PASSWORD` | Root password required to initialize the Compose database |
| `ACCESS_TOKEN_LIFETIME` | Access token lifetime in **seconds**, e.g. `900` |
| `REFRESH_TOKEN_LIFETIME` | Refresh token lifetime in **days**, e.g. `7` |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret |
| `AWS_S3_STORAGE_BUCKET_NAME` | S3 bucket for product images |
| `AWS_S3_REGION_NAME` | S3 region read by Django settings |
| `AWS_S3_ACCESS_KEY` | S3 access key |
| `AWS_S3_SECRET_ACCESS_KEY` | S3 secret access key |
| `ZARINPAL_MERCHANT_ID` | Zarinpal merchant identifier |
| `ZARINPAL_REQUEST` | Complete payment request endpoint URL |
| `ZARINPAL_VERIFY` | Complete payment verification endpoint URL |
| `ZARINPAL_STARTPAY` | Payment redirect URL prefix; the authority is appended directly |
| `ZARINPAL_CALLBACK_URL` | Public callback URL ending in `/api/v1/payments/callback/` |
| `ZARINPAL_SANDBOX` | Parsed setting; gateway URLs must still be configured explicitly |

For Google login, register a redirect URI matching your application's origin and `/api/v1/auth/google/callback/`. Start authorization by opening `/api/v1/auth/google/login/` in a browser.

Do not commit real credentials. `.env` is excluded by the repository's `.gitignore`.
## API Reference

| Documentation | Location |
| --- | --- |
| Swagger UI | `/api/docs/` |
| OpenAPI JSON schema | `/api/schema/` |
| Request and response contract | [backend/JSON_API.md](backend/JSON_API.md) |
| Swagger usage and schema export | [backend/OPENAPI.md](backend/OPENAPI.md) |

Documentation endpoints are public. Authorization is still enforced when executing API requests.
### Endpoints

All paths below are relative to `/api/v1/`.

| Endpoint | Purpose / access |
| --- | --- |
| `POST auth/register/` | Public registration and session creation |
| `POST auth/login/` | Public login |
| `POST auth/refresh/` | Refresh access token using the refresh cookie; no request body |
| `GET auth/google/login/` | Start Google authorization |
| `GET auth/google/callback/` | Complete Google authorization |
| `GET auth/sessions/` | List own active sessions; broader access for administrators |
| `POST auth/sessions/revoke/` | Revoke selected sessions |
| `POST auth/sessions/logout/` | Revoke the current session and clear the refresh cookie |
| `users/` | Own profile; account management for administrators |
| `categories/` | Public reads; administrator writes |
| `products/` | Public reads; administrator writes |
| `product-media/` | Public reads; administrator image uploads and writes |
| `addresses/` | Owner-scoped address management; administrator access |
| `carts/` | Owner-scoped cart management; administrator access |
| `cart-items/` | Items in the current user's carts, including for administrators |
| `orders/` | Order creation and owner-scoped reads; administrator access |
| `POST orders/{id}/change-address/` | Owner-only address change for a pending order |
| `POST orders/{id}/cancel/` | Cancel an accessible pending order |
| `coupons/` | Read own coupons; administrator creation and updates |
| `POST payments/{order_id}/` | Start payment for the current user's order |
| `GET payments/callback/` | Public gateway callback with `Authority` and `Status` |

ViewSet resources also expose detail paths such as `products/{id}/`. See Swagger for request schemas and supported operations. Direct `PUT`, `PATCH`, and `DELETE` operations on orders are explicitly rejected by the current view.
### Authentication and Content Types

For JSON:API resource requests, use:

```http
Accept: application/vnd.api+json
Content-Type: application/vnd.api+json
Authorization: Bearer ACCESS_TOKEN
```

Public endpoints do not require the authorization header. Successful registration, login, and refresh return an access token in `meta.access`. Refresh tokens are stored in the `refresh` cookie with `HttpOnly`, `Secure`, and `SameSite=Lax` attributes.

**Use HTTPS for browser-based refresh flows.** Local HTTP is useful for initial development and Bearer requests; do not rely on browser-specific localhost exceptions for Secure cookies. Session revocation prevents subsequent refreshes. Existing access tokens remain valid until expiry unless the account is disabled.

Resource and relationship IDs are strings. POST requests must omit client-generated IDs; PUT and PATCH requests must include a matching resource type and ID. Plain `application/json` bodies are rejected on JSON:API endpoints.

**Image upload exception:** `product-media/` accepts multipart or form data with `product` and `image` fields.
### Filtering and Pagination

```text
GET /api/v1/products/?filter[category]=1&sort=-price
GET /api/v1/products/?filter[min_price]=100&filter[max_price]=500
GET /api/v1/products/?filter[color]=black&filter[size]=medium
GET /api/v1/products/?include=category
GET /api/v1/products/?fields[products]=name,price,category
GET /api/v1/products/?page[size]=10
GET /api/v1/products/?page[cursor]=OPAQUE_CURSOR&page[size]=10
```

Product filters include `gender`, `category`, `name`, `size`, `price`, `color`, `min_price`, and `max_price`. The `name` filter uses exact matching.

Paginated responses provide a `data` array, `links.next`, `links.prev`, and `meta.pagination.page_size`. Default page sizes are 10 for products and addresses, and 20 for other paginated resources, with a maximum of 100. Follow the returned links while preserving filters and sort order. Total counts and numbered pagination are not provided.
## Usage Examples

### Register an Account

Send `POST /api/v1/auth/register/` with the JSON:API headers:

```json
{
  "data": {
    "type": "users",
    "attributes": {
      "username": "alice",
      "password": "example-password"
    }
  }
}
```

A successful response has status `201`, the new user in `data`, and an access token in `meta.access`. To log in later, send the same attributes to `auth/login/` using `data.type: "tokens"`.

### Create a Cart and Add an Item

With a Bearer token, send `POST /api/v1/carts/`:

```json
{
  "data": {
    "type": "carts"
  }
}
```

Then send `POST /api/v1/cart-items/`. Replace the example IDs and use the size and color defined on the product:

```json
{
  "data": {
    "type": "cart-items",
    "attributes": {
      "quantity": 2,
      "size": "medium",
      "color": "black"
    },
    "relationships": {
      "cart": { "data": { "type": "carts", "id": "1" } },
      "product": { "data": { "type": "products", "id": "12" } }
    }
  }
}
```

Adding the same active product, size, and color combination again increases its quantity.

### Place a Customer Order

Send `POST /api/v1/orders/` with a nonempty cart and an address owned by the authenticated customer:

```json
{
  "data": {
    "type": "orders",
    "relationships": {
      "cart": { "data": { "type": "carts", "id": "1" } },
      "address": { "data": { "type": "addresses", "id": "3" } },
      "coupon": { "data": { "type": "coupons", "id": "5" } }
    }
  }
}
```

The `coupon` relationship is optional. Reference coupons by resource ID, not their code. Customer prices and the initial order state are calculated on the server. Administrator order creation uses a separate serializer and execution path.
## Checkout and Payments

The customer checkout flow is:

1. Register or log in and obtain an access token.
2. Select a product, create an address, and create a cart.
3. Add valid product variants to the cart.
4. Create an order from the cart, address, and optional coupon.
5. Request payment with `POST /api/v1/payments/{order_id}/` and redirect the customer to the returned payment URL.
6. Receive the gateway callback and verify the payment. Successful verification changes a `pending` order to `active` and records the transaction reference.

For customer orders, checkout runs inside a database transaction, snapshots item prices, and soft-deletes the checked-out cart items. Totals are calculated as follows:

```text
price = sum(product.price * quantity)
subtotal = sum((product.price - product.discount_amount) * quantity)
discounted_price = subtotal - coupon_discount
```

A missing product discount is treated as zero. A percentage coupon applies to the subtotal after product discounts, and its discount amount is rounded to two decimal places using `ROUND_HALF_UP`. Coupons must belong to the customer and must not be expired.

The payment integration multiplies the stored order amount by **10** before sending it to the gateway, consistent with converting toman to rial. Keep catalog pricing and gateway settings consistent with this convention. Configure request, verification, and redirect URLs explicitly for your chosen gateway environment; `ZARINPAL_SANDBOX` does not select them automatically.
