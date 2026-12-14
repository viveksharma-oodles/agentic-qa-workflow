# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: booking-e2e.spec.ts >> Restful Booker — E2E Room Booking Lifecycle & Validations >> should reject inverted or past date ranges during availability search
- Location: ui_tests\booking-e2e.spec.ts:144:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByPlaceholder(/firstname/i).or(locator('input[name="firstname"]'))
Expected: visible
Timeout: 10000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByPlaceholder(/firstname/i).or(locator('input[name="firstname"]')) with timeout 10000ms
  - waiting for getByPlaceholder(/firstname/i).or(locator('input[name="firstname"]'))

```

```yaml
- navigation:
  - link "Shady Meadows B&B":
    - /url: /
  - list:
    - listitem:
      - link "Rooms":
        - /url: /#rooms
    - listitem:
      - link "Booking":
        - /url: /#booking
    - listitem:
      - link "Amenities":
        - /url: /#amenities
    - listitem:
      - link "Location":
        - /url: /#location
    - listitem:
      - link "Contact":
        - /url: /#contact
    - listitem:
      - link "Admin":
        - /url: /admin
- heading "Welcome to Shady Meadows B&B" [level=1]
- paragraph: Welcome to Shady Meadows, a delightful Bed & Breakfast nestled in the hills on Newingtonfordburyshire. A place so beautiful you will never want to leave. All our rooms have comfortable beds and we provide breakfast from the locally sourced supermarket. It is a delightful place.
- link "Book Now":
  - /url: "#booking"
- heading "Check Availability & Book Your Stay" [level=3]
- text: Check In
- textbox: 14/12/2026
- text: Check Out
- textbox: 15/12/2026
- button "Check Availability"
- heading "Our Rooms" [level=2]
- paragraph: Comfortable beds and delightful breakfast from locally sourced ingredients
- img "Single Room"
- heading "Single" [level=5]
- paragraph: Aenean porttitor mauris sit amet lacinia molestie. In posuere accumsan aliquet. Maecenas sit amet nisl massa. Interdum et malesuada fames ac ante.
- text:  TV  WiFi  Safe £100 per night
- link "Book now":
  - /url: /reservation/1?checkin=2026-12-14&checkout=2026-12-15
- img "Single Room"
- heading "Double" [level=5]
- paragraph: Vestibulum sollicitudin, lectus ac mollis consequat, lorem orci ultrices tellus, eleifend euismod tortor dui egestas erat. Phasellus et ipsum nisl.
- text:  TV  Radio  Safe £150 per night
- link "Book now":
  - /url: /reservation/2?checkin=2026-12-14&checkout=2026-12-15
- img "Single Room"
- heading "Suite" [level=5]
- paragraph: Etiam metus metus, fringilla ac sagittis id, consequat vel neque. Nunc commodo quis nisl nec posuere. Etiam at accumsan ex.
- text:  Radio  WiFi  Safe £225 per night
- link "Book now":
  - /url: /reservation/3?checkin=2026-12-14&checkout=2026-12-15
- heading "Our Location" [level=2]
- paragraph: Find us in the beautiful Newingtonfordburyshire countryside
- img
- link "Pigeon":
  - /url: https://pigeon-maps.js.org/
- text: "| ©"
- link "OpenStreetMap":
  - /url: https://www.openstreetmap.org/copyright
- text: contributors
- heading "Contact Information" [level=3]
- text: 
- heading "Address" [level=5]
- paragraph: Shady Meadows B&B, Shadows valley, Newingtonfordburyshire, Dilbery, N1 1AA
- text: 
- heading "Phone" [level=5]
- paragraph: "012345678901"
- text: 
- heading "Email" [level=5]
- paragraph: fake@fakeemail.com
- separator
- heading "Getting Here" [level=4]
- paragraph: Welcome to Shady Meadows, a delightful Bed & Breakfast nestled in the hills on Newingtonfordburyshire. A place so beautiful you will never want to leave. All our rooms have comfortable beds and we provide breakfast from the locally sourced supermarket. It is a delightful place.
- heading "Send Us a Message" [level=3]
- text: Name
- textbox "Name"
- text: Email
- textbox "Email"
- text: Phone
- textbox "Phone"
- text: Subject
- textbox "Subject"
- text: Message
- textbox
- button "Submit"
- contentinfo:
  - heading "Shady Meadows B&B" [level=5]
  - paragraph: Welcome to Shady Meadows, a delightful Bed & Breakfast nestled in the hills on Newingtonfordburyshire. A place so beautiful you will never want to leave. All our rooms have comfortable beds and we provide breakfast from the locally sourced supermarket. It is a delightful place.
  - link "":
    - /url: "#"
  - link "":
    - /url: "#"
  - link "":
    - /url: "#"
  - heading "Contact Us" [level=5]
  - list:
    - listitem:  Shady Meadows B&B, Shadows valley, Newingtonfordburyshire, Dilbery, N1 1AA
    - listitem:  012345678901
    - listitem:  fake@fakeemail.com
  - heading "Quick Links" [level=5]
  - list:
    - listitem:
      - link "Home":
        - /url: "#"
    - listitem:
      - link "Rooms":
        - /url: "#"
    - listitem:
      - link "Booking":
        - /url: "#"
    - listitem:
      - link "Contact":
        - /url: "#"
  - separator
  - text: restful-booker-platform v2.2 Created by
  - link "Mark Winteringham":
    - /url: http://www.mwtestconsultancy.co.uk
  - text: "- © 2019-26"
  - link "Cookie-Policy":
    - /url: /cookie
  - text: "-"
  - link "Privacy-Policy":
    - /url: /privacy
  - text: "-"
  - link "Admin panel":
    - /url: /admin
- alert
```

# Test source

```ts
  1   | import { expect, Locator, Page } from '@playwright/test';
  2   | import { DateRange, GuestDetails } from '../utils/testdata';
  3   | 
  4   | export class BookingPage {
  5   |   readonly page: Page;
  6   | 
  7   |   // Availability Search controls
  8   |   readonly checkInInput: Locator;
  9   |   readonly checkOutInput: Locator;
  10  |   readonly checkAvailabilityButton: Locator;
  11  | 
  12  |   // Room & Reservation controls
  13  |   readonly bookNowButtons: Locator;
  14  |   readonly reserveNowButton: Locator;
  15  |   readonly cancelFormButton: Locator;
  16  | 
  17  |   // Guest Form Inputs (supporting semantic placeholders & name attributes)
  18  |   readonly firstNameInput: Locator;
  19  |   readonly lastNameInput: Locator;
  20  |   readonly emailInput: Locator;
  21  |   readonly phoneInput: Locator;
  22  | 
  23  |   // Feedback & Validation banners
  24  |   readonly validationAlert: Locator;
  25  |   readonly bookingConfirmedHeading: Locator;
  26  |   readonly confirmationCard: Locator;
  27  | 
  28  |   constructor(page: Page) {
  29  |     this.page = page;
  30  | 
  31  |     this.checkInInput = page
  32  |       .locator('input[name="checkin"], label:has-text("Check In") + div input')
  33  |       .first();
  34  |     this.checkOutInput = page
  35  |       .locator('input[name="checkout"], label:has-text("Check Out") + div input')
  36  |       .first();
  37  |     this.checkAvailabilityButton = page.getByRole('button', {
  38  |       name: /check availability/i,
  39  |     });
  40  | 
  41  |     this.bookNowButtons = page.getByRole('link', { name: /book now/i }).or(
  42  |       page.getByRole('button', { name: /book (this room|now)/i })
  43  |     );
  44  |     this.reserveNowButton = page.getByRole('button', { name: /reserve now|^book$/i });
  45  |     this.cancelFormButton = page.getByRole('button', { name: /cancel/i });
  46  | 
  47  |     this.firstNameInput = page
  48  |       .getByPlaceholder(/firstname/i)
  49  |       .or(page.locator('input[name="firstname"]'));
  50  |     this.lastNameInput = page
  51  |       .getByPlaceholder(/lastname/i)
  52  |       .or(page.locator('input[name="lastname"]'));
  53  |     this.emailInput = page
  54  |       .getByPlaceholder(/email/i)
  55  |       .or(page.locator('input[name="email"]'));
  56  |     this.phoneInput = page
  57  |       .getByPlaceholder(/phone/i)
  58  |       .or(page.locator('input[name="phone"]'));
  59  | 
  60  |     this.validationAlert = page.locator('.alert-danger, [role="alert"].alert-danger');
  61  |     this.bookingConfirmedHeading = page.getByRole('heading', {
  62  |       name: /booking confirmed/i,
  63  |     });
  64  |     this.confirmationCard = page.locator('.confirmation-modal, .card:has-text("Booking Confirmed")');
  65  |   }
  66  | 
  67  |   async goto(): Promise<void> {
  68  |     await this.page.goto('/');
  69  |     await expect(this.page.locator('body')).toBeVisible();
  70  |   }
  71  | 
  72  |   async searchAvailability(dates: DateRange): Promise<void> {
  73  |     if (await this.checkInInput.isVisible()) {
  74  |       await this.checkInInput.fill(dates.checkInDisplay);
  75  |       await this.checkInInput.press('Enter');
  76  |       await this.checkOutInput.fill(dates.checkOutDisplay);
  77  |       await this.checkOutInput.press('Enter');
  78  |       await this.checkAvailabilityButton.click();
  79  |     }
  80  |   }
  81  | 
  82  |   async openFirstAvailableRoom(): Promise<void> {
  83  |     await expect(this.bookNowButtons.first()).toBeVisible();
  84  |     await this.bookNowButtons.first().click();
  85  | 
  86  |     // Handle multi-step reservation page where "Reserve Now" reveals the guest form
  87  |     if (await this.reserveNowButton.isVisible() && !(await this.firstNameInput.isVisible())) {
  88  |       await this.reserveNowButton.click();
  89  |     }
  90  | 
> 91  |     await expect(this.firstNameInput).toBeVisible();
      |                                       ^ Error: expect(locator).toBeVisible() failed
  92  |   }
  93  | 
  94  |   async fillGuestForm(guest: Partial<GuestDetails>): Promise<void> {
  95  |     if (guest.firstName !== undefined) {
  96  |       await this.firstNameInput.fill(guest.firstName);
  97  |     }
  98  |     if (guest.lastName !== undefined) {
  99  |       await this.lastNameInput.fill(guest.lastName);
  100 |     }
  101 |     if (guest.email !== undefined) {
  102 |       await this.emailInput.fill(guest.email);
  103 |     }
  104 |     if (guest.phone !== undefined) {
  105 |       await this.phoneInput.fill(guest.phone);
  106 |     }
  107 |   }
  108 | 
  109 |   async submitReservation(): Promise<void> {
  110 |     await this.reserveNowButton.last().click();
  111 |   }
  112 | 
  113 |   async createBooking(dates: DateRange, guest: GuestDetails): Promise<void> {
  114 |     await this.searchAvailability(dates);
  115 |     await this.openFirstAvailableRoom();
  116 |     await this.fillGuestForm(guest);
  117 |     await this.submitReservation();
  118 |   }
  119 | 
  120 |   async expectBookingConfirmed(dates?: DateRange): Promise<void> {
  121 |     await expect(this.bookingConfirmedHeading).toBeVisible();
  122 |     if (dates) {
  123 |       const confirmationText = await this.confirmationCard.innerText();
  124 |       expect(confirmationText).toContain(dates.checkInIso);
  125 |       expect(confirmationText).toContain(dates.checkOutIso);
  126 |     }
  127 |   }
  128 | 
  129 |   async getValidationErrorMessages(): Promise<string[]> {
  130 |     await expect(this.validationAlert).toBeVisible();
  131 |     const rawText = await this.validationAlert.innerText();
  132 |     return rawText
  133 |       .split('\n')
  134 |       .map((line) => line.trim())
  135 |       .filter(Boolean);
  136 |   }
  137 | }
```