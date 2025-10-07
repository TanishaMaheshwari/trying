import { clsx } from "clsx";
import { twMerge } from "tailwind-merge"

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

// Helper function for Indian currency formatting
export const formatIndianCurrency = (amount) => {
  const formatted = Math.abs(amount).toLocaleString('en-IN');
  return `₹${formatted}`;
};
