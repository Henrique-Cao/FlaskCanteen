# Bug & Issue Tracker

Use the top-level checkbox to track whether an issue is resolved. Check off the recommendation tasks as they are completed. Re-test fixes and update the status before closing an item.

## 📥 Triage

- [ ] Add newly spotted bugs here before categorizing them.

---

## 🚨 Critical — Security & Access Control

- [x] **[Auth / Categories] Anonymous users can create a category**
  - **Area:** Category creation route/API and UI visibility.
  - **Expected:** Unauthenticated users are denied; creation controls are hidden from non-admins.
  - **Actual:** Anonymous users can submit a request and create a menu category.
  - **Cause:** The `@admin_required` decorator protected admin routes, but not the corresponding API.
  - **Recommendations:**
    - [x] Enforce admin authorization on the server-side create handler; hiding the UI control is not sufficient.
    - [ ] Add tests for anonymous, regular-user, and admin requests.

---

## 🔴 High — Core Flows & Authentication

- [x] **[Order Tracking] Newly placed orders are not tracked**
  - **Area:** Order creation and tracking lookup.
  - **Expected:** Newly submitted orders appear and update on the confirmation/tracking page.
  - **Actual:** Tracking works for seeded records but fails or returns no result for newly created orders.
  - **Cause:** The order-code lookup query is incorrect.
  - **Recommendations:**
    - [x] Ensure order creation returns the same identifier that the tracking route queries.
    - [x] Add an integration test that creates an order and immediately tracks it.

- [x] **[Cart / Checkout] Successful checkout does not clear the session cart**
  - **Area:** Checkout/order submission handler.
  - **Expected:** The session cart is cleared after the order is saved successfully.
  - **Actual:** Previously ordered items remain in the session.
  - **Suspected cause:** Cart clearing is missing or is coupled to the tracking failure.
  - **Recommendations:**
    - [x] Clear the cart only after the database commit succeeds.
    - [x] Verify the session is updated and that a failed checkout preserves the cart.

- [ ] **[Navigation] Confirmation page prevents navigation**
  - **Area:** Order confirmation template/layout.
  - **Expected:** Users can navigate to the menu, tracker, and other relevant pages.
  - **Actual:** Links are missing, disabled, or do not work from the confirmation page.
  - **Cause:** Navigation links were invalid or incorrect.
  - **Recommendations:**
    - [ ] Repair the links and verify destinations from desktop and mobile layouts.
    - [ ] Add a template or browser test for confirmation-page navigation.

- [x] **[Admin Auth] Logout intermittently fails or needs multiple clicks**
  - **Area:** Admin navbar and logout handler.
  - **Expected:** One click logs the admin out and redirects cleanly.
  - **Actual:** Logout may do nothing or require repeated clicks.
  - **Cause:** The button ID was placed on the “Logout” label instead of its parent button.
  - **Recommendations:**
    - [x] Move the ID and event handling to the actual button.
    - [ ] Test logout with and without HTMX/JavaScript interactions.

---

## 🟡 Medium — Functional Bugs

- [ ] **[Admin Orders] Elapsed order time is missing or does not update**
  - **Area:** Admin order cards/kitchen display.
  - **Expected:** Each active order shows elapsed time and updates regularly.
  - **Actual:** Elapsed time is missing or static.
  - **Suspected cause:** Missing timestamp data on the card or missing client-side timer.
  - **Recommendations:**
    - [ ] Expose the order timestamp in a data attribute.
    - [ ] Add a timer that updates at a sensible interval and test timezone handling.

- [x] **[Analytics Dashboard] Graph timing is hardcoded**
  - **Area:** Analytics dashboard graph date/time ranges.
  - **Expected:** Graph periods reflect the selected or current reporting period.
  - **Actual:** Timing appears hardcoded.
  - **Recommendations:**
    - [x] Identify the hardcoded range and replace it with a configurable/date-driven period.
    - [ ] Add tests for period boundaries and empty data.

- [x] **[Menu] Category search bar does not work**
  - **Resolution:** The search bar was removed. Reopen this item if search is reintroduced or the removal was not intended.

---

## 🔐 Security & Reliability Audit
**Audit date:** 2026-12-06  
**Scope:** Flask routes, models/services, active HTMX templates and JavaScript, configuration, and tests.  
**Method:** Static audit only; the application and tests were not run because startup can create database tables. No exploitable customer-controlled XSS path was substantiated in active templates. Passwords use Werkzeug hashing, and checkout calculates prices from database menu prices rather than client-submitted prices.

### High Priority

- [ ] **[Security] Predictable Flask session signing key**
  - **Location:** [app/__init__.py](app/__init__.py#L27), `create_app`.
  - **Finding:** If `SECRET_KEY` is unset, the app uses the literal `default_secret_key`. Anyone who knows an admin user ID may be able to forge a Flask session and access admin routes.
  - **Recommendations:**
    - [ ] Require a strong, randomly generated secret at startup; fail safely if it is missing.
    - [ ] Rotate the key if the fallback has been used in a deployed environment.
    - [ ] Add a startup/configuration test that rejects the fallback key.

- [ ] **[Security / Privacy] Public order APIs disclose customer and order details**
  - **Location:** [app/api/order.py](app/api/order.py#L149), `get_orders`, `get_active_orders`, `get_order_details`.
  - **Finding:** Unauthenticated `GET /api/order/` and `/api/order/active` expose order lists; `GET /api/order/ORD-0001` exposes an individual order. Responses include customer names, phone numbers, order details, and kitchen notes.
  - **Recommendations:**
    - [ ] Require admin authorization for management/list endpoints.
    - [ ] Use a high-entropy per-order token for customer tracking.
    - [ ] Return only the minimum information required by customer tracking.
    - [ ] Add authorization tests for each endpoint.

### Medium Priority

- [ ] **[Security] Analytics API is publicly accessible**
  - **Location:** [app/api/analytics.py](app/api/analytics.py#L134), `get_analytics_data`.
  - **Finding:** Unauthenticated `GET /api/analytics/` returns revenue, order counts, rush hours, and best sellers.
  - **Recommendations:**
    - [ ] Require admin authorization.
    - [ ] Test that unauthenticated and non-admin requests are rejected.

- [ ] **[Security] Menu availability can be changed without authentication**
  - **Location:** [app/api/menu.py](app/api/menu.py#L183), `toggle_menu_item_visibility`.
  - **Finding:** An unauthenticated POST, such as `/api/menu/toggle/1/false`, can change item availability.
  - **Recommendations:**
    - [ ] Require admin authorization.
    - [ ] Add CSRF protection to the state-changing request.
    - [ ] Test that unauthorized requests cannot alter availability.

- [ ] **[Security] Session-authenticated menu updates lack CSRF protection**
  - **Locations:** [app/__init__.py](app/__init__.py#L17), `create_app`; [app/api/menu.py](app/api/menu.py#L111), `update_menu_item`.
  - **Finding:** The app does not initialize CSRF protection, and the menu update POST accepts changes without a token. A cross-site form may be able to submit changes while an admin is logged in.
  - **Recommendations:**
    - [ ] Enforce CSRF tokens on session-authenticated state changes, including HTMX and fetch requests.
    - [ ] Configure secure session-cookie attributes explicitly.
    - [ ] Add tests for missing, invalid, and valid CSRF tokens.

- [ ] **[Configuration] Debug mode can be enabled by default**
  - **Locations:** [app/__init__.py](app/__init__.py#L17), [config.py](config.py#L18), [run.py](run.py#L12).
  - **Finding:** With `FLASK_ENV` unset, configuration falls back to `DevelopmentConfig(DEBUG=True)`. The local server binds to loopback by default, but exposing it through a public bind or reverse proxy could expose debug error pages.
  - **Recommendations:**
    - [ ] Require explicit production configuration and keep debug mode off in production.
    - [ ] Use a production WSGI server rather than Flask’s development server.
    - [ ] Verify deployment settings do not expose the debugger.

- [ ] **[Menu] Adding an item without an image returns HTTP 500**
  - **Location:** [app/api/menu.py](app/api/menu.py#L55), `add_menu_item`.
  - **Finding:** `saved_filename` is assigned only when an image is uploaded, but is used unconditionally. A valid admin request without an image can trigger `UnboundLocalError`.
  - **Recommendations:**
    - [ ] Initialize the filename to the placeholder before optional upload handling.
    - [ ] Validate required fields and test both image and no-image submissions.

- [ ] **[Menu] Editing an item without a replacement image removes its current image**
  - **Location:** [app/api/menu.py](app/api/menu.py#L119), `update_menu_item`.
  - **Finding:** `saved_filename` defaults to `placeholder.jpg` and is assigned unconditionally. Editing only the name or price replaces the stored image path.
  - **Recommendations:**
    - [ ] Preserve the existing filename unless a valid replacement is uploaded.
    - [ ] Remove replaced files only after the database commit succeeds.
    - [ ] Test edits with and without a replacement image.

- [ ] **[Cart / Checkout] Unavailable items and invalid quantities can reach checkout**
  - **Locations:** [app/api/order.py](app/api/order.py#L85), `create_order`; [app/api/cart.py](app/api/cart.py#L89), `update_quantity`.
  - **Finding:** Checkout checks item existence but not `is_available`. Cart quantities lack strict integer, positive-value, and upper-bound validation. A request such as `{"item_id":"1","quantity":"x"}` can cause a type error and HTTP 500; fractional or very large values may also create invalid cart/order data.
  - **Recommendations:**
    - [ ] Validate quantities as bounded positive integers.
    - [ ] Reject unavailable items at checkout and reconcile stale cart items.
    - [ ] Return a client-safe validation error instead of HTTP 500.
    - [ ] Test malformed, fractional, negative, oversized, and unavailable-item requests.

- [ ] **[Orders] Order status transitions are not constrained**
  - **Location:** [app/api/order.py](app/api/order.py#L184), `update_order_status`, `complete_order`, `cancel_order`.
  - **Finding:** Completion and cancellation endpoints can overwrite existing states. A cancelled order can subsequently be completed, and a completed order can be cancelled.
  - **Recommendations:**
    - [ ] Centralize and enforce allowed status transitions.
    - [ ] Return `409 Conflict` for invalid transitions.
    - [ ] Set status timestamps only after a valid transition.
    - [ ] Test valid and invalid transition sequences.

- [ ] **[Orders] Concurrent checkouts can collide on order numbers**
  - **Location:** [app/api/order.py](app/api/order.py#L16), `_next_order_number` and `create_order`.
  - **Finding:** The code scans existing numbers and selects max + 1 outside a serialized allocation step. Concurrent checkouts can choose the same number; one may fail its unique constraint and return HTTP 500.
  - **Recommendations:**
    - [ ] Use a database-backed sequence/counter or collision-resistant identifier.
    - [ ] Handle unique conflicts with rollback and a safe retry where appropriate.
    - [ ] Add a concurrency test.

- [ ] **[Order Tracking] Polling changes transient state and does not stop for cancelled orders**
  - **Locations:** [app/order_confirmation/routes.py](app/order_confirmation/routes.py#L114); [app/templates/partials/_order_status_card.html](app/templates/partials/_order_status_card.html#L2).
  - **Finding:** A GET status-partial request changes `pending` to `preparing` only in memory, so a later request reloads the pending state. Cancelled orders map to step 1 and continue polling every 10 minutes.
  - **Recommendations:**
    - [ ] Keep GET requests side-effect free; persist state changes through mutation routes.
    - [ ] Treat cancelled and completed orders as terminal polling states.
    - [ ] Test persistence and polling behavior for each terminal status.

- [ ] **[Admin History] Date filters can fail or return unexpected results**
  - **Locations:** [app/services/order_service.py](app/services/order_service.py#L64), `get_filtered_orders_query`; [app/admin/routes.py](app/admin/routes.py#L139), `order_history`.
  - **Finding:** `/admin/history?start_date=not-a-date` raises an uncaught `ValueError`. The page always filters to completed orders but offers Pending and Cancelled filters, so those selections cannot return matching records.
  - **Recommendations:**
    - [ ] Validate date input and return a user-facing `400` response for invalid values.
    - [ ] Align available status filters with the query and canonical lowercase statuses.
    - [ ] Test invalid dates and each offered status filter.

- [ ] **[Analytics] Reporting periods use inconsistent timestamps and statuses**
  - **Location:** [app/api/analytics.py](app/api/analytics.py#L153), `get_analytics_data` / `_build_kpis`.
  - **Finding:** Current-period orders are bounded by `ready_at`, while prior-period orders are bounded by `created_at`. Both include ready and completed orders, although the KPI is named `orders_completed`. Orders created in one period and marked ready in another may be attributed inconsistently.
  - **Recommendations:**
    - [ ] Use the same event timestamp and status definition for both periods.
    - [ ] Align KPI names with the statuses being counted.
    - [ ] Test orders that cross reporting-period boundaries.

- [ ] **[Orders] Deleting a menu item can remove it from historical receipts**
  - **Locations:** [app/main/routes.py](app/main/routes.py#L32); [app/order_confirmation/routes.py](app/order_confirmation/routes.py#L91).
  - **Finding:** Order lines store snapshot names, but confirmation paths fetch or join the live menu item. Deleting an item used in an order can cause its historical line to be omitted. SQLite foreign-key enforcement is not enabled by the app factory, so dangling references may also be possible.
  - **Recommendations:**
    - [ ] Render historical order lines from `OrderItem` snapshots.
    - [ ] Configure SQLite foreign-key behavior deliberately.
    - [ ] Test receipts after a referenced menu item is deleted or archived.

- [ ] **[API / Services] Errors are not consistently translated or rolled back**
  - **Locations:** [app/api/categories.py](app/api/categories.py#L22); [app/api/menu.py](app/api/menu.py#L96); [app/api/analytics.py](app/api/analytics.py#L206); [app/services/order_service.py](app/services/order_service.py#L64).
  - **Finding:** Duplicate category names can raise an uncaught `IntegrityError`; some handlers return raw exception text; malformed dates escape the route.
  - **Recommendations:**
    - [ ] Validate input before persistence and roll back failed commits.
    - [ ] Map conflicts to `409` and invalid input to `400`.
    - [ ] Log implementation details while returning client-safe messages.
    - [ ] Test duplicate, malformed, and database-error cases.

- [ ] **[Date / Time] Date filtering depends on the host timezone**
  - **Locations:** [app/models.py](app/models.py#L69); [app/services/order_service.py](app/services/order_service.py#L51); [app/services/analytics_service.py](app/services/analytics_service.py#L8).
  - **Finding:** Orders default to Singapore-aware timestamps, but SQLite drops timezone metadata and several filters use naive `datetime.now()`. On a UTC host, “today” boundaries can shift.
  - **Recommendations:**
    - [ ] Persist and query timestamps consistently in UTC.
    - [ ] Convert to local time only for display and report grouping.
    - [ ] Test date boundaries under different host timezones.

### Low Priority — Improvements

- [ ] **[Performance] Order reads are unbounded and may trigger N+1 queries**
  - **Locations:** [app/api/order.py](app/api/order.py#L149); [app/admin/routes.py](app/admin/routes.py#L92); [app/api/analytics.py](app/api/analytics.py#L153).
  - **Finding:** Order history fetches all rows, and lazy item/menu relationships can issue further queries per order.
  - **Recommendations:**
    - [ ] Paginate and filter order lists.
    - [ ] Use eager loading or aggregate queries where appropriate.
    - [ ] Check query counts with representative data.

- [ ] **[Data Integrity] Money and domain constraints rely on application/UI validation**
  - **Location:** [app/models.py](app/models.py#L38), `MenuItem` / `OrderItem`.
  - **Finding:** Prices use binary floating-point and lack database checks; quantity also lacks a database constraint. Crafted admin updates may submit negative prices, and fractional-cent arithmetic can accumulate rounding errors.
  - **Recommendations:**
    - [ ] Use `Numeric`/`Decimal` for monetary values.
    - [ ] Validate bounds in application code and add suitable database constraints.
    - [ ] Test price and quantity boundary cases.

- [ ] **[Cart / HTMX] Rapid menu clicks can send duplicate cart requests**
  - **Location:** [app/templates/menu/menu.html](app/templates/menu/menu.html#L151).
  - **Finding:** Add/stepper buttons omit `hx-disabled-elt`, unlike cart modal buttons. Rapid clicks can issue duplicate requests and race with session-cookie updates.
  - **Recommendations:**
    - [ ] Disable the initiating control while a request is in flight.
    - [ ] Consider idempotency or serialized updates if races remain possible.
    - [ ] Test rapid repeated clicks.

- [ ] **[Accessibility / Navigation] Mobile links and controls have accessibility defects**
  - **Locations:** [app/templates/base.html](app/templates/base.html#L88); [app/templates/partials/_filter_dropdown.html](app/templates/partials/_filter_dropdown.html#L13); [app/templates/admin/manage_menu.html](app/templates/admin/manage_menu.html#L117).
  - **Finding:** Mobile Track and Cart links have empty `href` values; the filter button has malformed `aria-expanded` markup (`a ria-expanded`); admin menu images lack alt text, and some icon-only controls have no accessible name.
  - **Recommendations:**
    - [ ] Wire mobile links to real actions and correct the ARIA attribute.
    - [ ] Add image alt text and accessible names to icon-only controls.
    - [ ] Verify keyboard, screen-reader, and mobile behavior.

- [ ] **[Maintainability] Parallel or inactive implementations increase maintenance risk**
  - **Locations:** [app/services/analytics_service.py](app/services/analytics_service.py#L1), `analytics_service1.py` / `analytics_service2.py`; [app/menu/routes.py](app/menu/routes.py#L1); [app/orders/routes.py](app/orders/routes.py#L1).
  - **Finding:** The app factory registers the current `main`, `admin`, `api`, `cart`, and `order_confirmation` blueprints. Parallel menu/orders routes and alternate analytics/templates/scripts are not on that registration path. Fixes made in an inactive implementation may not affect the running app.
  - **Recommendations:**
    - [ ] Verify external imports and references before changing or deleting files.
    - [ ] Consolidate duplicate implementations or clearly archive inactive ones.
    - [ ] Document the active route/template path.

---

## Recommended Work Order

- [ ] **1. Secure access:** Replace unsafe secret/debug defaults; protect order and analytics reads and menu availability changes; add CSRF validation.
- [ ] **2. Protect order/cart integrity:** Validate checkout inputs and item availability, constrain status transitions, make order-number allocation race-safe, preserve historical snapshots, and fix menu image handling.
- [ ] **3. Improve errors and reporting:** Validate filters, normalize timestamps, align analytics periods, and return consistent client-safe API errors with explicit rollback.
- [ ] **4. Fix HTMX and accessibility:** Prevent duplicate cart mutations, stop terminal tracking polls, and repair navigation/ARIA behavior.
- [ ] **5. Improve performance and maintainability:** Paginate and eager-load order data, enforce money/domain constraints, and consolidate inactive code.
````// filepath: c:\Users\henri\Documents\Proj\canteenflask\BUGS.md
# Bug & Issue Tracker

Use the top-level checkbox to track whether an issue is resolved. Check off the recommendation tasks as they are completed. Re-test fixes and update the status before closing an item.

## 📥 Triage

- [ ] Add newly spotted bugs here before categorizing them.

---

## 🚨 Critical — Security & Access Control

- [x] **[Auth / Categories] Anonymous users can create a category**
  - **Area:** Category creation route/API and UI visibility.
  - **Expected:** Unauthenticated users are denied; creation controls are hidden from non-admins.
  - **Actual:** Anonymous users can submit a request and create a menu category.
  - **Cause:** The `@admin_required` decorator protected admin routes, but not the corresponding API.
  - **Recommendations:**
    - [x] Enforce admin authorization on the server-side create handler; hiding the UI control is not sufficient.
    - [ ] Add tests for anonymous, regular-user, and admin requests.

---

## 🔴 High — Core Flows & Authentication

- [x] **[Order Tracking] Newly placed orders are not tracked**
  - **Area:** Order creation and tracking lookup.
  - **Expected:** Newly submitted orders appear and update on the confirmation/tracking page.
  - **Actual:** Tracking works for seeded records but fails or returns no result for newly created orders.
  - **Cause:** The order-code lookup query is incorrect.
  - **Recommendations:**
    - [x] Ensure order creation returns the same identifier that the tracking route queries.
    - [x] Add an integration test that creates an order and immediately tracks it.

- [x] **[Cart / Checkout] Successful checkout does not clear the session cart**
  - **Area:** Checkout/order submission handler.
  - **Expected:** The session cart is cleared after the order is saved successfully.
  - **Actual:** Previously ordered items remain in the session.
  - **Suspected cause:** Cart clearing is missing or is coupled to the tracking failure.
  - **Recommendations:**
    - [x] Clear the cart only after the database commit succeeds.
    - [x] Verify the session is updated and that a failed checkout preserves the cart.

- [ ] **[Navigation] Confirmation page prevents navigation**
  - **Area:** Order confirmation template/layout.
  - **Expected:** Users can navigate to the menu, tracker, and other relevant pages.
  - **Actual:** Links are missing, disabled, or do not work from the confirmation page.
  - **Cause:** Navigation links were invalid or incorrect.
  - **Recommendations:**
    - [ ] Repair the links and verify destinations from desktop and mobile layouts.
    - [ ] Add a template or browser test for confirmation-page navigation.

- [x] **[Admin Auth] Logout intermittently fails or needs multiple clicks**
  - **Area:** Admin navbar and logout handler.
  - **Expected:** One click logs the admin out and redirects cleanly.
  - **Actual:** Logout may do nothing or require repeated clicks.
  - **Cause:** The button ID was placed on the “Logout” label instead of its parent button.
  - **Recommendations:**
    - [x] Move the ID and event handling to the actual button.
    - [ ] Test logout with and without HTMX/JavaScript interactions.

---

## 🟡 Medium — Functional Bugs

- [ ] **[Admin Orders] Elapsed order time is missing or does not update**
  - **Area:** Admin order cards/kitchen display.
  - **Expected:** Each active order shows elapsed time and updates regularly.
  - **Actual:** Elapsed time is missing or static.
  - **Suspected cause:** Missing timestamp data on the card or missing client-side timer.
  - **Recommendations:**
    - [ ] Expose the order timestamp in a data attribute.
    - [ ] Add a timer that updates at a sensible interval and test timezone handling.

- [x] **[Analytics Dashboard] Graph timing is hardcoded**
  - **Area:** Analytics dashboard graph date/time ranges.
  - **Expected:** Graph periods reflect the selected or current reporting period.
  - **Actual:** Timing appears hardcoded.
  - **Recommendations:**
    - [x] Identify the hardcoded range and replace it with a configurable/date-driven period.
    - [ ] Add tests for period boundaries and empty data.

- [x] **[Menu] Category search bar does not work**
  - **Resolution:** The search bar was removed. Reopen this item if search is reintroduced or the removal was not intended.

---

## 🔐 Security & Reliability Audit
**Audit date:** 2026-12-06  
**Scope:** Flask routes, models/services, active HTMX templates and JavaScript, configuration, and tests.  
**Method:** Static audit only; the application and tests were not run because startup can create database tables. No exploitable customer-controlled XSS path was substantiated in active templates. Passwords use Werkzeug hashing, and checkout calculates prices from database menu prices rather than client-submitted prices.

### High Priority

- [ ] **[Security] Predictable Flask session signing key**
  - **Location:** [app/__init__.py](app/__init__.py#L27), `create_app`.
  - **Finding:** If `SECRET_KEY` is unset, the app uses the literal `default_secret_key`. Anyone who knows an admin user ID may be able to forge a Flask session and access admin routes.
  - **Recommendations:**
    - [ ] Require a strong, randomly generated secret at startup; fail safely if it is missing.
    - [ ] Rotate the key if the fallback has been used in a deployed environment.
    - [ ] Add a startup/configuration test that rejects the fallback key.

- [ ] **[Security / Privacy] Public order APIs disclose customer and order details**
  - **Location:** [app/api/order.py](app/api/order.py#L149), `get_orders`, `get_active_orders`, `get_order_details`.
  - **Finding:** Unauthenticated `GET /api/order/` and `/api/order/active` expose order lists; `GET /api/order/ORD-0001` exposes an individual order. Responses include customer names, phone numbers, order details, and kitchen notes.
  - **Recommendations:**
    - [ ] Require admin authorization for management/list endpoints.
    - [ ] Use a high-entropy per-order token for customer tracking.
    - [ ] Return only the minimum information required by customer tracking.
    - [ ] Add authorization tests for each endpoint.

### Medium Priority

- [ ] **[Security] Analytics API is publicly accessible**
  - **Location:** [app/api/analytics.py](app/api/analytics.py#L134), `get_analytics_data`.
  - **Finding:** Unauthenticated `GET /api/analytics/` returns revenue, order counts, rush hours, and best sellers.
  - **Recommendations:**
    - [ ] Require admin authorization.
    - [ ] Test that unauthenticated and non-admin requests are rejected.

- [ ] **[Security] Menu availability can be changed without authentication**
  - **Location:** [app/api/menu.py](app/api/menu.py#L183), `toggle_menu_item_visibility`.
  - **Finding:** An unauthenticated POST, such as `/api/menu/toggle/1/false`, can change item availability.
  - **Recommendations:**
    - [ ] Require admin authorization.
    - [ ] Add CSRF protection to the state-changing request.
    - [ ] Test that unauthorized requests cannot alter availability.

- [ ] **[Security] Session-authenticated menu updates lack CSRF protection**
  - **Locations:** [app/__init__.py](app/__init__.py#L17), `create_app`; [app/api/menu.py](app/api/menu.py#L111), `update_menu_item`.
  - **Finding:** The app does not initialize CSRF protection, and the menu update POST accepts changes without a token. A cross-site form may be able to submit changes while an admin is logged in.
  - **Recommendations:**
    - [ ] Enforce CSRF tokens on session-authenticated state changes, including HTMX and fetch requests.
    - [ ] Configure secure session-cookie attributes explicitly.
    - [ ] Add tests for missing, invalid, and valid CSRF tokens.

- [ ] **[Configuration] Debug mode can be enabled by default**
  - **Locations:** [app/__init__.py](app/__init__.py#L17), [config.py](config.py#L18), [run.py](run.py#L12).
  - **Finding:** With `FLASK_ENV` unset, configuration falls back to `DevelopmentConfig(DEBUG=True)`. The local server binds to loopback by default, but exposing it through a public bind or reverse proxy could expose debug error pages.
  - **Recommendations:**
    - [ ] Require explicit production configuration and keep debug mode off in production.
    - [ ] Use a production WSGI server rather than Flask’s development server.
    - [ ] Verify deployment settings do not expose the debugger.

- [ ] **[Menu] Adding an item without an image returns HTTP 500**
  - **Location:** [app/api/menu.py](app/api/menu.py#L55), `add_menu_item`.
  - **Finding:** `saved_filename` is assigned only when an image is uploaded, but is used unconditionally. A valid admin request without an image can trigger `UnboundLocalError`.
  - **Recommendations:**
    - [ ] Initialize the filename to the placeholder before optional upload handling.
    - [ ] Validate required fields and test both image and no-image submissions.

- [ ] **[Menu] Editing an item without a replacement image removes its current image**
  - **Location:** [app/api/menu.py](app/api/menu.py#L119), `update_menu_item`.
  - **Finding:** `saved_filename` defaults to `placeholder.jpg` and is assigned unconditionally. Editing only the name or price replaces the stored image path.
  - **Recommendations:**
    - [ ] Preserve the existing filename unless a valid replacement is uploaded.
    - [ ] Remove replaced files only after the database commit succeeds.
    - [ ] Test edits with and without a replacement image.

- [ ] **[Cart / Checkout] Unavailable items and invalid quantities can reach checkout**
  - **Locations:** [app/api/order.py](app/api/order.py#L85), `create_order`; [app/api/cart.py](app/api/cart.py#L89), `update_quantity`.
  - **Finding:** Checkout checks item existence but not `is_available`. Cart quantities lack strict integer, positive-value, and upper-bound validation. A request such as `{"item_id":"1","quantity":"x"}` can cause a type error and HTTP 500; fractional or very large values may also create invalid cart/order data.
  - **Recommendations:**
    - [ ] Validate quantities as bounded positive integers.
    - [ ] Reject unavailable items at checkout and reconcile stale cart items.
    - [ ] Return a client-safe validation error instead of HTTP 500.
    - [ ] Test malformed, fractional, negative, oversized, and unavailable-item requests.

- [ ] **[Orders] Order status transitions are not constrained**
  - **Location:** [app/api/order.py](app/api/order.py#L184), `update_order_status`, `complete_order`, `cancel_order`.
  - **Finding:** Completion and cancellation endpoints can overwrite existing states. A cancelled order can subsequently be completed, and a completed order can be cancelled.
  - **Recommendations:**
    - [ ] Centralize and enforce allowed status transitions.
    - [ ] Return `409 Conflict` for invalid transitions.
    - [ ] Set status timestamps only after a valid transition.
    - [ ] Test valid and invalid transition sequences.

- [ ] **[Orders] Concurrent checkouts can collide on order numbers**
  - **Location:** [app/api/order.py](app/api/order.py#L16), `_next_order_number` and `create_order`.
  - **Finding:** The code scans existing numbers and selects max + 1 outside a serialized allocation step. Concurrent checkouts can choose the same number; one may fail its unique constraint and return HTTP 500.
  - **Recommendations:**
    - [ ] Use a database-backed sequence/counter or collision-resistant identifier.
    - [ ] Handle unique conflicts with rollback and a safe retry where appropriate.
    - [ ] Add a concurrency test.

- [ ] **[Order Tracking] Polling changes transient state and does not stop for cancelled orders**
  - **Locations:** [app/order_confirmation/routes.py](app/order_confirmation/routes.py#L114); [app/templates/partials/_order_status_card.html](app/templates/partials/_order_status_card.html#L2).
  - **Finding:** A GET status-partial request changes `pending` to `preparing` only in memory, so a later request reloads the pending state. Cancelled orders map to step 1 and continue polling every 10 minutes.
  - **Recommendations:**
    - [ ] Keep GET requests side-effect free; persist state changes through mutation routes.
    - [ ] Treat cancelled and completed orders as terminal polling states.
    - [ ] Test persistence and polling behavior for each terminal status.

- [ ] **[Admin History] Date filters can fail or return unexpected results**
  - **Locations:** [app/services/order_service.py](app/services/order_service.py#L64), `get_filtered_orders_query`; [app/admin/routes.py](app/admin/routes.py#L139), `order_history`.
  - **Finding:** `/admin/history?start_date=not-a-date` raises an uncaught `ValueError`. The page always filters to completed orders but offers Pending and Cancelled filters, so those selections cannot return matching records.
  - **Recommendations:**
    - [ ] Validate date input and return a user-facing `400` response for invalid values.
    - [ ] Align available status filters with the query and canonical lowercase statuses.
    - [ ] Test invalid dates and each offered status filter.

- [ ] **[Analytics] Reporting periods use inconsistent timestamps and statuses**
  - **Location:** [app/api/analytics.py](app/api/analytics.py#L153), `get_analytics_data` / `_build_kpis`.
  - **Finding:** Current-period orders are bounded by `ready_at`, while prior-period orders are bounded by `created_at`. Both include ready and completed orders, although the KPI is named `orders_completed`. Orders created in one period and marked ready in another may be attributed inconsistently.
  - **Recommendations:**
    - [ ] Use the same event timestamp and status definition for both periods.
    - [ ] Align KPI names with the statuses being counted.
    - [ ] Test orders that cross reporting-period boundaries.

- [ ] **[Orders] Deleting a menu item can remove it from historical receipts**
  - **Locations:** [app/main/routes.py](app/main/routes.py#L32); [app/order_confirmation/routes.py](app/order_confirmation/routes.py#L91).
  - **Finding:** Order lines store snapshot names, but confirmation paths fetch or join the live menu item. Deleting an item used in an order can cause its historical line to be omitted. SQLite foreign-key enforcement is not enabled by the app factory, so dangling references may also be possible.
  - **Recommendations:**
    - [ ] Render historical order lines from `OrderItem` snapshots.
    - [ ] Configure SQLite foreign-key behavior deliberately.
    - [ ] Test receipts after a referenced menu item is deleted or archived.

- [ ] **[API / Services] Errors are not consistently translated or rolled back**
  - **Locations:** [app/api/categories.py](app/api/categories.py#L22); [app/api/menu.py](app/api/menu.py#L96); [app/api/analytics.py](app/api/analytics.py#L206); [app/services/order_service.py](app/services/order_service.py#L64).
  - **Finding:** Duplicate category names can raise an uncaught `IntegrityError`; some handlers return raw exception text; malformed dates escape the route.
  - **Recommendations:**
    - [ ] Validate input before persistence and roll back failed commits.
    - [ ] Map conflicts to `409` and invalid input to `400`.
    - [ ] Log implementation details while returning client-safe messages.
    - [ ] Test duplicate, malformed, and database-error cases.

- [ ] **[Date / Time] Date filtering depends on the host timezone**
  - **Locations:** [app/models.py](app/models.py#L69); [app/services/order_service.py](app/services/order_service.py#L51); [app/services/analytics_service.py](app/services/analytics_service.py#L8).
  - **Finding:** Orders default to Singapore-aware timestamps, but SQLite drops timezone metadata and several filters use naive `datetime.now()`. On a UTC host, “today” boundaries can shift.
  - **Recommendations:**
    - [ ] Persist and query timestamps consistently in UTC.
    - [ ] Convert to local time only for display and report grouping.
    - [ ] Test date boundaries under different host timezones.

### Low Priority — Improvements

- [ ] **[Performance] Order reads are unbounded and may trigger N+1 queries**
  - **Locations:** [app/api/order.py](app/api/order.py#L149); [app/admin/routes.py](app/admin/routes.py#L92); [app/api/analytics.py](app/api/analytics.py#L153).
  - **Finding:** Order history fetches all rows, and lazy item/menu relationships can issue further queries per order.
  - **Recommendations:**
    - [ ] Paginate and filter order lists.
    - [ ] Use eager loading or aggregate queries where appropriate.
    - [ ] Check query counts with representative data.

- [ ] **[Data Integrity] Money and domain constraints rely on application/UI validation**
  - **Location:** [app/models.py](app/models.py#L38), `MenuItem` / `OrderItem`.
  - **Finding:** Prices use binary floating-point and lack database checks; quantity also lacks a database constraint. Crafted admin updates may submit negative prices, and fractional-cent arithmetic can accumulate rounding errors.
  - **Recommendations:**
    - [ ] Use `Numeric`/`Decimal` for monetary values.
    - [ ] Validate bounds in application code and add suitable database constraints.
    - [ ] Test price and quantity boundary cases.

- [ ] **[Cart / HTMX] Rapid menu clicks can send duplicate cart requests**
  - **Location:** [app/templates/menu/menu.html](app/templates/menu/menu.html#L151).
  - **Finding:** Add/stepper buttons omit `hx-disabled-elt`, unlike cart modal buttons. Rapid clicks can issue duplicate requests and race with session-cookie updates.
  - **Recommendations:**
    - [ ] Disable the initiating control while a request is in flight.
    - [ ] Consider idempotency or serialized updates if races remain possible.
    - [ ] Test rapid repeated clicks.

- [ ] **[Accessibility / Navigation] Mobile links and controls have accessibility defects**
  - **Locations:** [app/templates/base.html](app/templates/base.html#L88); [app/templates/partials/_filter_dropdown.html](app/templates/partials/_filter_dropdown.html#L13); [app/templates/admin/manage_menu.html](app/templates/admin/manage_menu.html#L117).
  - **Finding:** Mobile Track and Cart links have empty `href` values; the filter button has malformed `aria-expanded` markup (`a ria-expanded`); admin menu images lack alt text, and some icon-only controls have no accessible name.
  - **Recommendations:**
    - [ ] Wire mobile links to real actions and correct the ARIA attribute.
    - [ ] Add image alt text and accessible names to icon-only controls.
    - [ ] Verify keyboard, screen-reader, and mobile behavior.

- [ ] **[Maintainability] Parallel or inactive implementations increase maintenance risk**
  - **Locations:** [app/services/analytics_service.py](app/services/analytics_service.py#L1), `analytics_service1.py` / `analytics_service2.py`; [app/menu/routes.py](app/menu/routes.py#L1); [app/orders/routes.py](app/orders/routes.py#L1).
  - **Finding:** The app factory registers the current `main`, `admin`, `api`, `cart`, and `order_confirmation` blueprints. Parallel menu/orders routes and alternate analytics/templates/scripts are not on that registration path. Fixes made in an inactive implementation may not affect the running app.
  - **Recommendations:**
    - [ ] Verify external imports and references before changing or deleting files.
    - [ ] Consolidate duplicate implementations or clearly archive inactive ones.
    - [ ] Document the active route/template path.

---

## Recommended Work Order

- [ ] **1. Secure access:** Replace unsafe secret/debug defaults; protect order and analytics reads and menu availability changes; add CSRF validation.
- [ ] **2. Protect order/cart integrity:** Validate checkout inputs and item availability, constrain status transitions, make order-number allocation race-safe, preserve historical snapshots, and fix menu image handling.
- [ ] **3. Improve errors and reporting:** Validate filters, normalize timestamps, align analytics periods, and return consistent client-safe API errors with explicit rollback.
- [ ] **4. Fix HTMX and accessibility:** Prevent duplicate cart mutations, stop terminal tracking polls, and repair navigation/ARIA behavior.
- [ ] **5. Improve performance and maintainability:** Paginate and eager-load order data, enforce money/domain constraints, and consolidate inactive code.