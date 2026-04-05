/**
 * Date utilities for monthly navigation.
 */

/**
 * Returns the first day of the month as a Date object.
 * If no date is provided, returns the first day of the current month.
 */
export const getFirstDayOfMonth = (date: Date = new Date()): Date => {
  return new Date(date.getFullYear(), date.getMonth(), 1);
};

/**
 * Formats a Date object as a YYYY-MM-DD string.
 */
export const formatDateToISO = (date: Date): string => {
  return date.toISOString().split('T')[0];
};

/**
 * Returns the name of the month and year (e.g., "March 2025").
 */
export const formatMonthYear = (date: Date): string => {
  return date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
};

/**
 * Returns a date shifted by a number of months.
 */
export const addMonths = (date: Date, months: number): Date => {
  const newDate = new Date(date);
  newDate.setMonth(newDate.getMonth() + months);
  return newDate;
};
