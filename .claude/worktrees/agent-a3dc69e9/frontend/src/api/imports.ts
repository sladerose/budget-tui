import { apiClient } from './client';

export interface ImportResult {
  added: number;
  skipped: number;
  opening_balance_cents: number;
  closing_balance_cents: number;
  reconciled: boolean;
  discrepancy_cents: number;
  batch_id: string;
}

export async function uploadStatement(accountId: string, file: File): Promise<ImportResult> {
  const formData = new FormData();
  formData.append('account_id', accountId);
  formData.append('file', file);
  const { data } = await apiClient.post<ImportResult>('/api/v1/imports', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}
