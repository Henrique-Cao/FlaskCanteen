# Bug & Issue Tracker

## 📥 Triage (Raw Notes)
*Dump newly spotted bugs here before categorizing them.*
- [ ] 

---

## 🚨 Critical (Security & Access Control)

### [Auth / Categories] Anonymous users can create a category
- [x] **Status:** To Do
- **Area:** Category creation route / endpoint & UI visibility
- **Expected:** Unauthenticated users are blocked (401/403 or redirected to login), and creation controls are hidden from non-admins.
- **Actual:** An anonymous user can submit and create a new menu category.
- **Action:** Enforce server-side admin authentication/role checks on the POST/create handler (not just hiding the button in the template).
- **Cause:** @admin_required decorator was applied to only admin routes and APIs did not get the same corverage
---

## 🔴 High Priority (Core Flows & Auth)

### [Order Tracking] Tracking only works for seeded data, not newly placed orders
- [x] **Status:** To Do
- **Area:** Order creation & order lookup/tracking query
- **Expected:** Newly submitted orders appear and update properly on the order confirmation/tracking page.
- **Actual:** Tracking works on pre-seeded database records but fails or returns nothing for newly inserted orders.
- **Suspect Cause:** Mismatch between the ID/token returned on order creation and what the tracking route queries (e.g., primary key vs. order code, session binding, or uncommitted/missing default status field).
- **Cause:** Query for orders code is incorrect
### [Cart / Checkout] Placing an order does not clear the session cart
- [x] **Status:** To Do
- **Area:** Checkout / order submission handler
- **Expected:** Once an order is successfully saved, the active session cart is cleared.
- **Actual:** Previous cart items remain in the session after placing an order.
- **Suspect Cause:** Missing `session.pop('cart', None)` (or equivalent cart reset + `session.modified = True`) after DB commit.
- **Cause:** Linked to broken tracker
### [Navigation] Cannot navigate to other tabs/pages from the order confirmation page
- [x] **Status:** To Do
- **Area:** Order confirmation template / layout navigation
- **Expected:** Users can navigate back to the menu, order tracker, or other tabs from the confirmation screen.
- **Actual:** Navigation links/tabs are missing, disabled, or trapped on the confirmation view.

- **Cause:** Navigation links were not valid/correct

### [Admin Auth] Admin logout button intermittently fails or requires multiple clicks
- [x] **Status:** To Do
- **Area:** Admin navbar / logout handler
- **Expected:** A single click logs the admin out immediately and redirects cleanly.
- **Actual:** Clicking logout sometimes does nothing or requires multiple clicks.
- **Suspect Cause:** Overlapping clickable elements/z-index, form/HTMX swap conflict, or JS event listener firing inconsistently.

- **Cause:** Button id was placed in the "Logout" label instead of the parent button it is in
---

## 🟡 Medium Priority (Functional Bugs)

### [Menu] Category search bar does not work
- [x] **Status:** To Do
- **Area:** Menu search input & filtering logic (frontend JS or backend query)
- **Expected:** Typing in the search bar filters menu items/categories dynamically or on submit.
- **Actual:** Search input does not filter results.
- removed search bar

### [Admin Orders] Time elapsed is not shown or updated
- [x] **Status:** To Do
- **Area:** Admin orders / kitchen display cards
- **Expected:** Each active order displays how long ago it was placed and increments live (e.g., every second or minute).
- **Actual:** Elapsed time is missing or static.
- **Suspect Cause:** Missing timestamp data attribute on the order card or missing client-side `setInterval` timer calculation.

### [Analytics Dashboard] Graph timing is hardcoded
- [ ] **Status:** To Do
- **

---

## Comprehensive Read-Only Code Audit (2026-12-06)

Scope: Flask routes, models/services, active HTMX templates and JavaScript, configuration, and tests. The audit was static; the application and tests were not run because application startup can create database tables. No exploitable customer-controlled XSS path was substantiated in the active templates. Passwords use Werkzeug hashing, and checkout calculates prices/totals from database menu prices rather than client-submitted prices.

### Security findings summary

| # | Severity | File | Lines | Finding | Confidence |
|---|---|---|---|---|---|
| 1 | HIGH | [app/__init__.py](app/__init__.py#L27) | 27 | Predictable fallback Flask secret can enable session forgery if deployed without configuration | 9/10 |
| 2 | HIGH | [app/api/order.py](app/api/order.py#L149) | 149-169 | Public order APIs expose customer and order details | 10/10 |
| 3 | MEDIUM | [app/api/analytics.py](app/api/analytics.py#L134) | 134-204 | Analytics API exposes operational business data without authentication | 10/10 |
| 4 | MEDIUM | [app/api/menu.py](app/api/menu.py#L183) | 183-189 | Public endpoint can change menu availability | 10/10 |
| 5 | MEDIUM | [app/api/menu.py](app/api/menu.py#L111) | 111-138 | Session-authenticated menu updates lack CSRF validation | 8/10 |
| 6 | MEDIUM | [config.py](config.py#L18) | 18-19, 32-36 | Default configuration enables debug mode, risky if the development server is exposed | 8/10 |

### 1. Critical / High Priority

No confirmed Critical-severity finding. High findings:

1. **Predictable session signing key — HIGH.** Location: [app/__init__.py](app/__init__.py#L27), `create_app`. With `SECRET_KEY` unset, Flask uses the literal `default_secret_key`. Someone who knows an admin user ID could forge a Flask session and request `/admin/orders`. **Fix:** require a strong random secret at startup; rotate it if this fallback has been used.
2. **Unauthenticated order data disclosure — HIGH.** Location: [app/api/order.py](app/api/order.py#L149), `get_orders`, `get_active_orders`, `get_order_details`. Without logging in, `GET /api/order/` or `/api/order/active` returns all orders; `GET /api/order/ORD-0001` returns an individual order. Responses include customer names, phone numbers, order details, and kitchen notes. **Fix:** require admin authorization for management/list endpoints; use a high-entropy per-order token and return minimal details for customer tracking.

### 2. Medium Priority

3. **Public analytics — MEDIUM.** Location: [app/api/analytics.py](app/api/analytics.py#L134), `get_analytics_data`. Unauthenticated `GET /api/analytics/` returns revenue, order counts, rush hours, and best sellers. **Fix:** protect the endpoint with admin authorization.
4. **Public menu-availability mutation — MEDIUM.** Location: [app/api/menu.py](app/api/menu.py#L183), `toggle_menu_item_visibility`. Unauthenticated `POST /api/menu/toggle/1/false` commits an availability change. **Fix:** require admin authorization and CSRF validation.
5. **Missing CSRF protection — MEDIUM.** Locations: [app/__init__.py](app/__init__.py#L17), `create_app`; [app/api/menu.py](app/api/menu.py#L111), `update_menu_item`. The app does not initialize CSRF protection, and the session-authenticated form POST accepts changes without a token. Shortly after admin login, a cross-site form can POST menu fields to `/api/menu/update/1` in browsers that send the recently created Lax cookie on a top-level POST. **Fix:** enforce CSRF tokens on session-authenticated state changes, including HTMX and fetch requests, and explicitly configure secure session-cookie attributes.
6. **Unsafe debug default — MEDIUM.** Locations: [app/__init__.py](app/__init__.py#L17), [config.py](config.py#L18), [run.py](run.py#L12). With `FLASK_ENV` unset, the default maps to `DevelopmentConfig(DEBUG=True)`. The local server binds to loopback by default, but exposing it through a public bind/reverse proxy can expose debug error pages. **Fix:** require explicit production configuration, keep DEBUG off, and use a production WSGI server.
7. **Adding an item without an image returns 500 — MEDIUM.** Location: [app/api/menu.py](app/api/menu.py#L55), `add_menu_item`. `saved_filename` is assigned only in the non-empty upload branch, then always used. An authorized admin POSTing valid item fields without an image triggers `UnboundLocalError`. **Fix:** initialize it to the placeholder filename before optional upload handling; validate all fields.
8. **Editing an item without a replacement image removes its image — MEDIUM.** Location: [app/api/menu.py](app/api/menu.py#L119), `update_menu_item`. `saved_filename` defaults to `placeholder.jpg` and is assigned unconditionally. Editing only the name or price therefore replaces the stored image path. **Fix:** preserve the existing filename unless a valid replacement is uploaded; remove replaced files only after successful commit.
9. **Unavailable items and invalid quantities can reach checkout — MEDIUM.** Locations: [app/api/order.py](app/api/order.py#L85), `create_order`; [app/api/cart.py](app/api/cart.py#L89), `update_quantity`. Checkout verifies item existence but not `is_available`; cart quantity has no strict integer, positive-value, or upper-bound validation. Add an item, have it marked unavailable, then checkout: an order can still be created. Posting `{"item_id":"1","quantity":"x"}` to `/api/cart/update_quantity` triggers a type error and 500; fractional or very large values can also cause invalid cart/order data. **Fix:** validate bounded integer quantities and reject unavailable items at checkout; reconcile stale cart items.
10. **Order status transitions are not constrained — MEDIUM.** Location: [app/api/order.py](app/api/order.py#L184), `update_order_status`, `complete_order`, `cancel_order`. The dedicated completion/cancellation endpoints overwrite any existing state. Cancel an order, then `PUT /api/order/<id>/complete`; it succeeds. Completing then cancelling also succeeds. **Fix:** centralize allowed transitions and return `409 Conflict` for invalid transitions; set timestamps only on valid transitions.
11. **Concurrent checkouts can collide on order numbers — MEDIUM.** Location: [app/api/order.py](app/api/order.py#L16), `_next_order_number` and `create_order`. The code scans existing numbers and picks max+1 outside a serialized allocation step. Two simultaneous checkouts can choose the same number; one commit then fails against the unique constraint with 500. **Fix:** use a database-backed sequence/counter or collision-resistant identifier; handle/retry unique conflicts with rollback.
12. **Tracking poll changes transient state and never stops for cancellation — MEDIUM.** Locations: [app/order_confirmation/routes.py](app/order_confirmation/routes.py#L114); [app/templates/partials/_order_status_card.html](app/templates/partials/_order_status_card.html#L2). A GET status-partial request changes pending to `preparing` only in memory, so a later request reloads pending. Cancelled orders map to step 1 and continue `every 10m` polling. **Fix:** keep GET rendering side-effect free, persist real state changes through mutations, and treat cancelled/completed as terminal poll states.
13. **History filters can fail or return unexpected results — MEDIUM.** Locations: [app/services/order_service.py](app/services/order_service.py#L64), `get_filtered_orders_query`; [app/admin/routes.py](app/admin/routes.py#L139), `order_history`. `/admin/history?start_date=not-a-date` raises uncaught `ValueError`. The page always filters to completed orders, but offers Pending and `Cancelled` filters; selecting those cannot show matching records. **Fix:** validate date inputs and return a user-facing 400; align status choices with the query and canonical lowercase statuses.
14. **Analytics periods are inconsistent — MEDIUM.** Location: [app/api/analytics.py](app/api/analytics.py#L153), `get_analytics_data` / `_build_kpis`. Current-period orders are bounded by `ready_at`; prior-period orders are bounded by `created_at`. Both include ready and completed orders, while the KPI is named `orders_completed`. An order created in one period and marked ready in another can be attributed inconsistently. **Fix:** use the same event timestamp and status definition for both periods.
15. **Deleting a menu item can remove it from historic receipts — MEDIUM.** Locations: [app/main/routes.py](app/main/routes.py#L32); [app/order_confirmation/routes.py](app/order_confirmation/routes.py#L91). Order lines retain snapshot names, but confirmation paths fetch/join the live menu item. Delete an item that appears in an order and open that confirmation; the historical line can be omitted. SQLite foreign-key enforcement is not enabled by the app factory, so dangling references may be possible. **Fix:** render from `OrderItem` snapshots and configure SQLite foreign-key behavior deliberately.
16. **Errors are not consistently translated or rolled back — MEDIUM.** Locations: [app/api/categories.py](app/api/categories.py#L22); [app/api/menu.py](app/api/menu.py#L96); [app/api/analytics.py](app/api/analytics.py#L206); [app/services/order_service.py](app/services/order_service.py#L64). Duplicate category names can raise an uncaught `IntegrityError`; some handlers return raw exception text; malformed dates escape the route. **Fix:** validate before persistence, rollback failed commits, map conflicts to 409 and invalid input to 400, and log implementation details while returning client-safe messages.
17. **Date filtering depends on host timezone — MEDIUM.** Locations: [app/models.py](app/models.py#L69); [app/services/order_service.py](app/services/order_service.py#L51); [app/services/analytics_service.py](app/services/analytics_service.py#L8). Orders default to Singapore-aware timestamps, but SQLite drops timezone metadata and several filters use naive `datetime.now()`. On a UTC host, “today” boundaries can shift. **Fix:** persist UTC, use consistent UTC query boundaries, and convert only for display/report grouping.

### 3. Low Priority / Improvements

18. **Unbounded order reads and N+1 queries.** Locations: [app/api/order.py](app/api/order.py#L149); [app/admin/routes.py](app/admin/routes.py#L92); [app/api/analytics.py](app/api/analytics.py#L153). Loading order history fetches all rows; lazy item/menu relationships can issue further queries per order. **Fix:** paginate/filter lists and use eager loading or aggregate queries.
19. **Money and domain constraints rely on application/UI validation.** Location: [app/models.py](app/models.py#L38), `MenuItem` / `OrderItem`. Prices use binary floating-point and lack database checks; quantity also lacks a DB constraint. A crafted admin update can submit a negative price; fractional-cent arithmetic can accumulate rounding errors. **Fix:** use `Numeric`/`Decimal`, validate bounds, and add suitable DB constraints.
20. **Menu HTMX controls permit rapid duplicate cart requests.** Location: [app/templates/menu/menu.html](app/templates/menu/menu.html#L151). Add/stepper buttons omit `hx-disabled-elt`, unlike cart modal buttons. Rapid clicks can issue duplicate requests and race with session-cookie updates. **Fix:** disable the initiating control while requests are in flight; consider idempotency/serialized updates if needed.
21. **Navigation and accessibility defects.** Locations: [app/templates/base.html](app/templates/base.html#L88); [app/templates/partials/_filter_dropdown.html](app/templates/partials/_filter_dropdown.html#L13); [app/templates/admin/manage_menu.html](app/templates/admin/manage_menu.html#L117). Mobile Track and Cart links have empty `href`; the filter button has malformed `aria-expanded` markup (`a ria-expanded`); admin menu images lack alt text and some icon-only controls have no accessible name. **Fix:** wire real actions, correct ARIA, add alt/accessible labels, and verify keyboard/mobile behavior.
22. **Parallel/inactive implementations increase maintenance risk.** Locations: [app/services/analytics_service.py](app/services/analytics_service.py#L1), `analytics_service1.py` / `analytics_service2.py`; [app/menu/routes.py](app/menu/routes.py#L1); [app/orders/routes.py](app/orders/routes.py#L1). The app factory registers the current `main`, `admin`, `api`, `cart`, and `order_confirmation` blueprints; parallel menu/orders routes and alternate analytics/templates/scripts are not on that registration path. A fix in an inactive implementation may not affect the running app. **Fix:** verify external imports, then consolidate or clearly archive inactive implementations.

### Implementation plan

1. **Security boundary:** replace unsafe secret/debug defaults; protect order and analytics reads and menu visibility changes; add CSRF validation.
2. **Order/cart integrity:** validate checkout inputs and availability, constrain lifecycle transitions, make order-number allocation race-safe, preserve historical snapshots, and fix menu image handling.
3. **Errors and reporting:** validate filters, normalize timestamps, align analytics periods, and return consistent client-safe API errors with explicit rollback.
4. **HTMX and accessibility:** prevent rapid duplicate cart mutations, stop terminal tracking polls, repair navigation/ARIA behavior.
5. **Performance and maintainability:** paginate/eager-load order data, enforce money/domain constraints, and consolidate inactive code.