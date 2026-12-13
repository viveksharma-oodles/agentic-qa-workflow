import { expect, Locator, Page } from '@playwright/test';
import { DateRange, GuestDetails } from '../utils/testdata';

export class BookingPage {
  readonly page: Page;

  // Availability Search controls
  readonly checkInInput: Locator;
  readonly checkOutInput: Locator;
  readonly checkAvailabilityButton: Locator;

  // Room & Reservation controls
  readonly bookNowButtons: Locator;
  readonly reserveNowButton: Locator;
  readonly cancelFormButton: Locator;

  // Guest Form Inputs (supporting semantic placeholders & name attributes)
  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly emailInput: Locator;
  readonly phoneInput: Locator;

  // Feedback & Validation banners
  readonly validationAlert: Locator;
  readonly bookingConfirmedHeading: Locator;
  readonly confirmationCard: Locator;

  constructor(page: Page) {
    this.page = page;

    this.checkInInput = page
      .locator('input[name="checkin"], label:has-text("Check In") + div input')
      .first();
    this.checkOutInput = page
      .locator('input[name="checkout"], label:has-text("Check Out") + div input')
      .first();
    this.checkAvailabilityButton = page.getByRole('button', {
      name: /check availability/i,
    });

    this.bookNowButtons = page.getByRole('link', { name: /book now/i }).or(
      page.getByRole('button', { name: /book (this room|now)/i })
    );
    this.reserveNowButton = page.getByRole('button', { name: /reserve now|^book$/i });
    this.cancelFormButton = page.getByRole('button', { name: /cancel/i });

    this.firstNameInput = page
      .getByPlaceholder(/firstname/i)
      .or(page.locator('input[name="firstname"]'));
    this.lastNameInput = page
      .getByPlaceholder(/lastname/i)
      .or(page.locator('input[name="lastname"]'));
    this.emailInput = page
      .getByPlaceholder(/email/i)
      .or(page.locator('input[name="email"]'));
    this.phoneInput = page
      .getByPlaceholder(/phone/i)
      .or(page.locator('input[name="phone"]'));

    this.validationAlert = page.locator('.alert-danger, [role="alert"].alert-danger');
    this.bookingConfirmedHeading = page.getByRole('heading', {
      name: /booking confirmed/i,
    });
    this.confirmationCard = page.locator('.confirmation-modal, .card:has-text("Booking Confirmed")');
  }

  async goto(): Promise<void> {
    await this.page.goto('/');
    await expect(this.page.locator('body')).toBeVisible();
  }

  async searchAvailability(dates: DateRange): Promise<void> {
    if (await this.checkInInput.isVisible()) {
      await this.checkInInput.fill(dates.checkInDisplay);
      await this.checkInInput.press('Enter');
      await this.checkOutInput.fill(dates.checkOutDisplay);
      await this.checkOutInput.press('Enter');
      await this.checkAvailabilityButton.click();
    }
  }

  async openFirstAvailableRoom(): Promise<void> {
    await expect(this.bookNowButtons.first()).toBeVisible();
    await this.bookNowButtons.first().click();

    // Handle multi-step reservation page where "Reserve Now" reveals the guest form
    if (await this.reserveNowButton.isVisible() && !(await this.firstNameInput.isVisible())) {
      await this.reserveNowButton.click();
    }

    await expect(this.firstNameInput).toBeVisible();
  }

  async fillGuestForm(guest: Partial<GuestDetails>): Promise<void> {
    if (guest.firstName !== undefined) {
      await this.firstNameInput.fill(guest.firstName);
    }
    if (guest.lastName !== undefined) {
      await this.lastNameInput.fill(guest.lastName);
    }
    if (guest.email !== undefined) {
      await this.emailInput.fill(guest.email);
    }
    if (guest.phone !== undefined) {
      await this.phoneInput.fill(guest.phone);
    }
  }

  async submitReservation(): Promise<void> {
    await this.reserveNowButton.last().click();
  }

  async createBooking(dates: DateRange, guest: GuestDetails): Promise<void> {
    await this.searchAvailability(dates);
    await this.openFirstAvailableRoom();
    await this.fillGuestForm(guest);
    await this.submitReservation();
  }

  async expectBookingConfirmed(dates?: DateRange): Promise<void> {
    await expect(this.bookingConfirmedHeading).toBeVisible();
    if (dates) {
      const confirmationText = await this.confirmationCard.innerText();
      expect(confirmationText).toContain(dates.checkInIso);
      expect(confirmationText).toContain(dates.checkOutIso);
    }
  }

  async getValidationErrorMessages(): Promise<string[]> {
    await expect(this.validationAlert).toBeVisible();
    const rawText = await this.validationAlert.innerText();
    return rawText
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean);
  }
}