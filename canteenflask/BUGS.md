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
- [ ] **Status:** To Do
- **Area:** Menu search input & filtering logic (frontend JS or backend query)
- **Expected:** Typing in the search bar filters menu items/categories dynamically or on submit.
- **Actual:** Search input does not filter results.

### [Admin Orders] Time elapsed is not shown or updated
- [x] **Status:** To Do
- **Area:** Admin orders / kitchen display cards
- **Expected:** Each active order displays how long ago it was placed and increments live (e.g., every second or minute).
- **Actual:** Elapsed time is missing or static.
- **Suspect Cause:** Missing timestamp data attribute on the order card or missing client-side `setInterval` timer calculation.

### [Analytics Dashboard] Graph timing is hardcoded
- [ ] **Status:** To Do
- **