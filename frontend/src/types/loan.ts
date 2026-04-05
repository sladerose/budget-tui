export interface LoanBase {
  interest_rate: number;
  initial_principal_cents: number;
  start_date: string;
  term_months: number;
  monthly_payment_cents: number;
}

export interface LoanCreate extends LoanBase {}

export interface LoanRead extends LoanBase {
  id: string;
  account_id: string;
}

export interface AmortizationRow {
  month: string;
  balance_cents: number;
  interest_cents: number;
  principal_cents: number;
  total_payment_cents: number;
  is_projection: boolean;
}
