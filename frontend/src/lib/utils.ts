import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatZAR(cents: number | null): string {
  if (cents === null) return 'No imports yet';
  const rands = cents / 100;
  const [intPart, decPart] = rands.toFixed(2).split('.');
  const intFormatted = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  return `R ${intFormatted}.${decPart}`;
}
