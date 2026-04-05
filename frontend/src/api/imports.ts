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

export interface DiscoveryResult {
  institution: string;
  account_identifier: string | null;
  period_start: string | null;
  period_end: string | null;
  is_encrypted: boolean;
}

export async function uploadStatement(accountId: string, file: File): Promise<ImportResult> {
  const formData = new FormData();
  formData.append('account_id', accountId);
  formData.append('file', file);
  const { data } = await apiClient.post<ImportResult>('/api/v1/imports/', formData);
  return data;
}

export async function discoverPdf(file: File): Promise<DiscoveryResult> {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await apiClient.post<DiscoveryResult>('/api/v1/imports/discover', formData);
  return data;
}
