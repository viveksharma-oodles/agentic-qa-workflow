export interface GuestDetails {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
}

export interface DateRange {
  checkInIso: string;   // YYYY-MM-DD
  checkOutIso: string;  // YYYY-MM-DD
  checkInDisplay: string;  // DD/MM/YYYY
  checkOutDisplay: string; // DD/MM/YYYY
}

/**
 * Format a Date object into ISO (YYYY-MM-DD) and UI display (DD/MM/YYYY).
 */
function formatDate(d: Date): { iso: string; display: string } {
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return {
    iso: `${yyyy}-${mm}-${dd}`,
    display: `${dd}/${mm}/${yyyy}`,
  };
}

/**
 * Generate a collision-resistant future date window relative to today.
 */
export function buildFutureDateRange(startOffsetDays = 30, nights = 3): DateRange {
  const start = new Date();
  start.setDate(start.getDate() + startOffsetDays);

  const end = new Date(start);
  end.setDate(end.getDate() + nights);

  const checkIn = formatDate(start);
  const checkOut = formatDate(end);

  return {
    checkInIso: checkIn.iso,
    checkOutIso: checkOut.iso,
    checkInDisplay: checkIn.display,
    checkOutDisplay: checkOut.display,
  };
}

/**
 * Generate unique synthetic guest data per test run.
 */
export function createGuestDetails(overrides: Partial<GuestDetails> = {}): GuestDetails {
  const runId = Math.random().toString(36).substring(2, 8);
  return {
    firstName: `QA_${runId}`,
    lastName: `Tester_${runId}`,
    email: `qa.${runId}@example.com`,
    phone: '+15550192834',
    ...overrides,
  };
}