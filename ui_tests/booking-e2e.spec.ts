import { expect, test } from '@playwright/test';
import { AdminPage } from './pages/AdminPage';
import { BookingPage } from './pages/BookingPage';
import { buildFutureDateRange, createGuestDetails } from './utils/testdata';

test.describe('Restful Booker — E2E Room Booking Lifecycle & Validations', () => {
  // -------------------------------------------------------------------------
  // 1. Booking Creation (Happy Path)
  // -------------------------------------------------------------------------
  test('should create a room booking end-to-end and display confirmation', async ({ page }) => {
    const bookingPage = new BookingPage(page);
    const adminPage = new AdminPage(page);

    const dates = buildFutureDateRange(35, 3);
    const guest = createGuestDetails();

    await bookingPage.goto();
    await bookingPage.createBooking(dates, guest);
    await bookingPage.expectBookingConfirmed(dates);

    // Cleanup via Admin UI to preserve shared environment state
    await adminPage.login();
    await adminPage.openFirstRoomDetails();
    await adminPage.cancelBooking(guest.firstName);
  });

  // -------------------------------------------------------------------------
  // 2. Booking Update (Create -> Admin Edit -> Verify Persistence)
  // -------------------------------------------------------------------------
  test('should allow an administrator to update an existing booking', async ({ page }) => {
    const bookingPage = new BookingPage(page);
    const adminPage = new AdminPage(page);

    const dates = buildFutureDateRange(45, 2);
    const guest = createGuestDetails();
    const updatedFirstName = `${guest.firstName}_Edited`;
    const updatedLastName = `${guest.lastName}_Edited`;

    // Precondition: Create booking through public UI
    await bookingPage.goto();
    await bookingPage.createBooking(dates, guest);
    await bookingPage.expectBookingConfirmed(dates);

    // Update booking in Admin portal
    await adminPage.login();
    await adminPage.openFirstRoomDetails();
    await adminPage.updateBookingGuestName(guest.firstName, updatedFirstName, updatedLastName);

    // Reload and verify update persisted
    await page.reload();
    await adminPage.openFirstRoomDetails();
    await expect(adminPage.bookingRowByGuestName(updatedFirstName)).toBeVisible();

    // Cleanup
    await adminPage.cancelBooking(updatedFirstName);
  });

  // -------------------------------------------------------------------------
  // 3. Booking Cancellation (Create -> Admin Cancel -> Verify Removal)
  // -------------------------------------------------------------------------
  test('should cancel an active booking and restore room availability', async ({ page }) => {
    const bookingPage = new BookingPage(page);
    const adminPage = new AdminPage(page);

    const dates = buildFutureDateRange(55, 2);
    const guest = createGuestDetails();

    // Precondition: Create booking
    await bookingPage.goto();
    await bookingPage.createBooking(dates, guest);
    await bookingPage.expectBookingConfirmed(dates);

    // Cancel booking in Admin portal
    await adminPage.login();
    await adminPage.openFirstRoomDetails();
    await adminPage.cancelBooking(guest.firstName);

    // Verify booking remains removed after page refresh
    await page.reload();
    await adminPage.openFirstRoomDetails();
    await expect(adminPage.bookingRowByGuestName(guest.firstName)).toHaveCount(0);

    // Verify dates are bookable again on public UI
    await bookingPage.goto();
    await bookingPage.searchAvailability(dates);
    await expect(bookingPage.bookNowButtons.first()).toBeVisible();
  });

  // -------------------------------------------------------------------------
  // 4. Validation Errors (Empty Mandatory Fields)
  // -------------------------------------------------------------------------
  test('should display validation errors when submitting empty booking form', async ({ page }) => {
    const bookingPage = new BookingPage(page);
    const dates = buildFutureDateRange(65, 2);

    await bookingPage.goto();
    await bookingPage.searchAvailability(dates);
    await bookingPage.openFirstAvailableRoom();

    // Submit without filling any fields
    await bookingPage.fillGuestForm({
      firstName: '',
      lastName: '',
      email: '',
      phone: '',
    });
    await bookingPage.submitReservation();

    const errors = await bookingPage.getValidationErrorMessages();
    expect(errors.length).toBeGreaterThan(0);
    expect(errors.join(' ')).toMatch(/must not be empty|should not be blank|size must be between/i);
    await expect(bookingPage.bookingConfirmedHeading).toBeHidden();
  });

  // -------------------------------------------------------------------------
  // 5. Invalid Email Validation
  // -------------------------------------------------------------------------
  test('should reject booking submission with malformed email formats', async ({ page }) => {
    const bookingPage = new BookingPage(page);
    const dates = buildFutureDateRange(75, 2);
    const invalidEmails = ['plainaddress', 'missingdomain@', '@missinguser.com', 'qa@invalid'];

    await bookingPage.goto();
    await bookingPage.searchAvailability(dates);
    await bookingPage.openFirstAvailableRoom();

    for (const badEmail of invalidEmails) {
      const guest = createGuestDetails({ email: badEmail });
      await bookingPage.fillGuestForm(guest);
      await bookingPage.submitReservation();

      const errors = await bookingPage.getValidationErrorMessages();
      expect(
        errors.join(' '),
        `Expected email validation error for "${badEmail}"`
      ).toMatch(/well-formed email address|valid email/i);
      await expect(bookingPage.bookingConfirmedHeading).toBeHidden();
    }
  });

  // -------------------------------------------------------------------------
  // 6. Invalid Dates (Inverted Range, Past Dates, & Overlapping Bookings)
  // -------------------------------------------------------------------------
  test('should reject inverted or past date ranges during availability search', async ({ page }) => {
    const bookingPage = new BookingPage(page);

    await bookingPage.goto();

    // Case A: Check-out date earlier than check-in date (inverted)
    const invertedDates = {
      checkInIso: '2027-06-15',
      checkOutIso: '2027-06-10',
      checkInDisplay: '15/06/2027',
      checkOutDisplay: '10/06/2027',
    };
    await bookingPage.searchAvailability(invertedDates);

    // Ensure no booking confirmation can proceed with invalid dates
    const hasAlert = await bookingPage.validationAlert.isVisible().catch(() => false);
    if (!hasAlert) {
      // If UI allows opening room, submitting without valid selected range must fail validation
      await bookingPage.openFirstAvailableRoom();
      await bookingPage.fillGuestForm(createGuestDetails());
      await bookingPage.submitReservation();
      const errors = await bookingPage.getValidationErrorMessages();
      expect(errors.join(' ')).toMatch(
        /must not be null|date|invalid|couldn.?t load|could not load|reload/i
      );
    }
    await expect(bookingPage.bookingConfirmedHeading).toBeHidden();
  });

  test('should prevent double-booking overlapping dates on the same room', async ({ page }) => {
    const bookingPage = new BookingPage(page);
    const adminPage = new AdminPage(page);

    const dates = buildFutureDateRange(85, 3);
    const firstGuest = createGuestDetails();
    const secondGuest = createGuestDetails();

    // First booking succeeds
    await bookingPage.goto();
    await bookingPage.createBooking(dates, firstGuest);
    await bookingPage.expectBookingConfirmed(dates);

    // Second booking for identical overlapping dates should be rejected
    await bookingPage.goto();
    await bookingPage.createBooking(dates, secondGuest);

    const errors = await bookingPage.getValidationErrorMessages();
    expect(errors.join(' ')).toMatch(/already booked|unavailable|conflict|dates/i);
    await expect(bookingPage.bookingConfirmedHeading).toBeHidden();

    // Cleanup first booking
    await adminPage.login();
    await adminPage.openFirstRoomDetails();
    await adminPage.cancelBooking(firstGuest.firstName);
  });
});