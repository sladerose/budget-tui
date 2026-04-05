import { apiClient } from './client';
import type { LoanRead, LoanCreate, AmortizationRow } from '@/types/loan';

export async function getLoanDetails(accountId: string): Promise<LoanRead> {
  const response = await apiClient.get<LoanRead>(`/loans/${accountId}`);
  return response.data;
}

export async function upsertLoanDetails(accountId: string, data: LoanCreate): Promise<LoanRead> {
  const response = await apiClient.put<LoanRead>(`/loans/${accountId}`, data);
  return response.data;
}

export async function getLoanSchedule(
  accountId: string, 
  extraPaymentCents: number = 0
): Promise<AmortizationRow[]> {
  const response = await apiClient.get<AmortizationRow[]>(`/loans/${accountId}/schedule`, {
    params: { extra_payment_cents: extraPaymentCents }
  });
  return response.data.map(row => ({
    ...row,
    displayMonth: new Date(row.month).toLocaleDateString(undefined, { month: 'short', year: '2-digit' })
  }));
}
