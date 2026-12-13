import { expect, Locator, Page } from '@playwright/test';

export class AdminPage {
  readonly page: Page;

  // Auth Locators
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly loginButton: Locator;
  readonly logoutLink: Locator;

  // Room & Booking Management Locators
  readonly roomRows: Locator;

  constructor(page: Page) {
    this.page = page;

    this.usernameInput = page
      .getByPlaceholder(/username/i)
      .or(page.locator('#username, input[name="username"]'));
    this.passwordInput = page
      .getByPlaceholder(/password/i)
      .or(page.locator('#password, input[name="password"]'));
    this.loginButton = page.getByRole('button', { name: /login/i });
    this.logoutLink = page.getByRole('link', { name: /logout/i });

    this.roomRows = page.locator('[data-testid="roomlisting"], .room-details, .row.detail');
  }

  async goto(): Promise<void> {
    await this.page.goto('/admin');
  }

  async login(
    username = process.env.RB_ADMIN_USER ?? 'admin',
    password = process.env.RB_ADMIN_PASSWORD ?? 'password'
  ): Promise<void> {
    await this.goto();
    if (await this.usernameInput.isVisible()) {
      await this.usernameInput.fill(username);
      await this.passwordInput.fill(password);
      await this.loginButton.click();
    }
    await expect(this.logoutLink).toBeVisible();
  }

  async openFirstRoomDetails(): Promise<void> {
    await expect(this.roomRows.first()).toBeVisible();
    await this.roomRows.first().click();
  }

  bookingRowByGuestName(firstName: string): Locator {
    return this.page.locator(`.row:has-text("${firstName}"), tr:has-text("${firstName}")`).first();
  }

  async updateBookingGuestName(
    currentFirstName: string,
    newFirstName: string,
    newLastName?: string
  ): Promise<void> {
    const row = this.bookingRowByGuestName(currentFirstName);
    await expect(row).toBeVisible();

    // Click Edit icon/button within the booking row
    const editTrigger = row
      .locator('.bookingEdit, [aria-label="Edit"], button:has-text("Edit")')
      .first();
    await editTrigger.click();

    const firstNameField = row
      .locator('input[name="firstname"], input')
      .nth(0);
    await firstNameField.fill(newFirstName);

    if (newLastName) {
      const lastNameField = row
        .locator('input[name="lastname"], input')
        .nth(1);
      await lastNameField.fill(newLastName);
    }

    const saveTrigger = row
      .locator('.confirmBookingEdit, [aria-label="Save"], button:has-text("Save")')
      .first();
    await saveTrigger.click();

    await expect(this.bookingRowByGuestName(newFirstName)).toBeVisible();
  }

  async cancelBooking(firstName: string): Promise<void> {
    const row = this.bookingRowByGuestName(firstName);
    await expect(row).toBeVisible();

    const deleteTrigger = row
      .locator('.bookingDelete, [aria-label="Delete"], button:has-text("Delete"), .fa-trash')
      .first();
    await deleteTrigger.click();

    await expect(this.bookingRowByGuestName(firstName)).toBeHidden();
  }
}