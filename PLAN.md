# Samundar Resorts & Restaurant

## 1. Project Scope

Build a local hotel room reservation website for Samundar Resorts & Restaurant in Shiroda, Maharashtra. The first release will support one hotel location and hotel room bookings only.

The website will use Python, FastAPI, server-rendered basic HTML pages, SQLite for local development, and a configurable payment boundary. The first payment implementation will be a mock gateway. Real Razorpay integration will be considered in a later phase.

GitHub publishing and deployment are explicitly out of scope until the local website is reviewed and accepted.

## 2. Hotel Information

- **Name:** Samundar Resorts & Restaurant
- **Address:** Shiroda - Velagar Rd, Shiroda, Velagar, Maharashtra 416518
- **Phone:** 094038 53075
- **Hours:** Open 24 hours
- **Location model:** Single location for the initial release
- **Images:** Local placeholder images initially; supplied hotel images can be added later
- **Language:** English
- **Reference:** https://vengaseacliff.com/ for page organization, categories, navigation, and breadcrumbs

The reference site will guide information architecture and user flow. Its images and content will not be copied.

## 3. First-Release Features

### Public pages

- Home
- Accommodation listing and room details
- Rooms listing
- Room details
- Booking/search page
- About the hotel
- Photo Gallery with Landscape, Rooms, and Restaurant categories using placeholders
- Location page with map placeholder and travel information
- Contact page with contact details and inquiry form
- Booking confirmation
- Downloadable PDF receipt
- Breadcrumb navigation

The page grouping follows the reference site's visible top-level categories: Home, Accommodation, Photo Gallery, Location, and Contact. The local site adds direct reservation, booking management, mock payment, and PDF receipt workflows while remaining suitable for a single-location resort.

### Room data

Start with placeholder room data for:

- Standard Room
- Deluxe Room

Room records should support later administration of names, descriptions, images, amenities, occupancy, prices, and availability. Room prices will initially be simple configurable values. GST, service charges, discounts, coupons, and seasonal pricing are deferred.

### Booking flow

Guests can search and book without registration. Registered customers can optionally create an account and log in with email and password.

Minimum booking and registration information:

- Full name
- Email address
- Postal address
- Mobile number
- Check-in date
- Check-out date
- Room type
- Number of guests
- Number of rooms, where applicable

Users can later modify:

- Dates
- Guest count
- Contact information
- Room type

Users can cancel through either:

- A booking reference with matching email or mobile number
- Their authenticated customer account

The system must validate dates, guest counts, room capacity, required contact fields, and booking ownership before accepting changes or cancellation.

### Stay rules

- Default check-in: 11:00 AM
- Default check-out: 11:00 AM on the following day
- Check-in and check-out times must be stored as configurable settings for future admin management
- Cancellation and refund policy: display clearly marked placeholder policy text until the business supplies final rules

### Payment

The first release will use a mock payment provider with a provider interface that can later be replaced by Razorpay.

The mock flow must support:

- Partial payment
- Full payment
- Successful payment
- Failed payment
- Cancelled payment

The partial-payment amount is a placeholder configuration value. The payment screen must show the selected payment mode and any placeholder condition text. A booking becomes unavailable to other users only after the mock payment reports success.

Payment records must include an internal transaction reference, amount, payment mode, status, timestamp, and provider name. No real card or banking credentials will be collected or stored.

### Confirmation and receipt

After successful payment, provide:

- Booking confirmation page
- Booking reference
- Guest and stay summary
- Room and pricing summary
- Payment status
- Downloadable PDF receipt

Email delivery is deferred for the initial local release. The booking model and service boundary should leave room for a future notification provider.

## 4. Deferred Features

These are intentionally excluded from the first release but should remain possible through maintainable boundaries and extensible data models:

- Admin dashboard
- Admin management of rooms, prices, availability, bookings, customers, and images
- Customer ratings and review submission
- Google review retrieval or synchronization
- Razorpay or another real payment gateway
- GST and service-charge calculation
- Discounts, coupons, and seasonal pricing
- Final cancellation and refund rules
- Email, SMS, WhatsApp, or other notifications
- Multiple hotel locations
- Additional booking fields

Customer ratings should be designed so a later integration can import or display Google review data. Any future Google integration must use an approved Google API or another permitted data source rather than scraping search-result pages.

## 5. Proposed Technology

- **Backend:** Python with FastAPI
- **HTML rendering:** FastAPI-compatible server-side templates
- **Frontend:** Basic HTML, CSS, and minimal JavaScript where needed
- **Database:** SQLite file for local development; MySQL migration is planned for a later phase
- **ORM/database access:** A maintainable Python database layer with migrations or an equivalent repeatable schema setup
- **Authentication:** Secure password hashing, session-based or token-based authentication appropriate for server-rendered pages
- **PDF:** A Python PDF generation library
- **Payments:** Mock provider interface first; Razorpay adapter later
- **Configuration:** Environment variables for database credentials, application secrets, and future payment credentials

## 6. Maintainability and Security Requirements

- Keep room, booking, payment, customer, and review concerns separated.
- Use reusable templates, shared navigation, breadcrumbs, and form components.
- Use database constraints and transactions for booking and payment state changes.
- Re-check room availability inside the booking transaction after successful payment to prevent overlapping reservations.
- Validate and normalize all user input on the server; client-side validation is supplementary only.
- Hash passwords with a modern password-hashing algorithm; never store plain-text passwords.
- Use secure session handling and protect authenticated actions from unauthorized access.
- Add CSRF protection to state-changing browser forms.
- Use parameterized queries or an ORM to prevent SQL injection.
- Escape user-controlled values in rendered HTML.
- Do not log passwords, payment details, or unnecessary personal data.
- Keep secrets in environment variables and provide a safe example configuration file without secrets.
- Add security headers and controlled error responses that do not expose internals.
- Validate uploaded files and defer actual image-upload administration until the admin phase.
- Record payment status transitions and booking changes for traceability.

## 7. Suggested Local Project Structure

```text
hotel_website/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   ├── services/
│   │   ├── booking_service.py
│   │   ├── payment_service.py
│   │   └── receipt_service.py
│   ├── templates/
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
├── tests/
├── migrations/
├── .env.example
├── requirements.txt
├── README.md
└── PLAN.md
```

The structure is intentionally ready for later admin routers, admin templates, payment adapters, notification providers, and review integrations without requiring a redesign.

## 8. Data Model Direction

Initial entities should include:

- `customers`
- `rooms`
- `room_amenities` or an extensible room-amenity representation
- `bookings`
- `booking_rooms`
- `payments`
- `application_settings`

Future-ready entities or integration boundaries may include:

- `admin_users` and roles
- `reviews`
- `review_sources`
- `notifications`
- `room_images`

A booking must preserve the price and room details used at the time of booking so later room-price changes do not rewrite historical receipts.

## 9. Development Stages

### Stage 1: Requirement and design approval

- Review this plan and confirm the agreed scope.
- Confirm the placeholder room data and placeholder policy wording.
- Confirm the local MySQL database name and user setup before implementation.

### Stage 2: Local project foundation

- Create the FastAPI project structure.
- Configure environment-based settings.
- Connect to local MySQL.
- Add the initial schema and repeatable database setup.
- Add a basic health check and shared template layout.

### Stage 3: Public hotel experience

- Build the responsive HTML pages.
- Add navigation, breadcrumbs, placeholder images, room categories, room details, and contact information.
- Keep content and room records data-driven so they can later be managed by an admin dashboard.

### Stage 4: Booking and customer accounts

- Implement room search and availability.
- Implement guest booking.
- Implement optional registration and email/password login.
- Implement booking lookup, modification, and cancellation.
- Add server-side validation and authorization checks.

### Stage 5: Mock payment and reservation locking

- Implement partial and full mock payment flows.
- Implement success, failure, and cancellation outcomes.
- Lock room availability only after successful payment.
- Add transaction handling for overlapping-booking protection.

### Stage 6: Confirmation and PDF receipt

- Build the confirmation page.
- Generate and download a PDF receipt.
- Verify that historical booking and payment data appears correctly.

### Stage 7: Security, tests, and local review

- Add security protections listed above.
- Test validation, availability, concurrent booking behavior, authentication, cancellation, modification, payment outcomes, and PDF generation.
- Run the website locally and review desktop and mobile layouts.
- Fix local issues and obtain approval before considering future phases.

### Future Stage 8: Business administration

- Add authenticated admin dashboard.
- Manage rooms, prices, availability, bookings, customers, gallery images, settings, and payment terms.

### Future Stage 9: External integrations

- Replace or extend the mock payment adapter with Razorpay after credentials and business requirements are ready.
- Add email notifications if SMTP or another provider is selected.
- Add approved Google review retrieval and customer rating workflows.

### Future Stage 10: GitHub and deployment

- Plan repository publishing and deployment only after the local website is finalized and explicitly approved.

## 10. Acceptance Criteria for the Local Release

- A visitor can browse rooms and submit a valid reservation as a guest.
- A visitor can optionally register and log in with email and password.
- A customer can find, modify, and cancel an eligible booking.
- Invalid dates, guest counts, contact details, and unavailable rooms are rejected clearly.
- Mock payment supports partial/full selection and success/failure/cancelled outcomes.
- A room is blocked only after successful payment.
- Successful bookings display a confirmation page and produce a downloadable PDF receipt.
- The UI includes navigation, breadcrumbs, forms, validation messages, success/error messages, data display, and responsive layouts.
- No real payment credentials, customer passwords, or sensitive data are stored insecurely.
- The application runs against the local SQLite development database.
- No GitHub push or deployment is performed as part of this release.

## 11. Approval Gate

No application code should be written until this plan and its stages have been reviewed and approved. Implementation should begin with Stage 1 completion and proceed one stage at a time with local validation.
