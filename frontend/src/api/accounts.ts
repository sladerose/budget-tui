import { apiClient } from './client';

export interface AccountRead {
  id: string;
  name: string;
  type: 'CHEQUE' | 'SAVINGS' | 'LOAN';
  institution: string;
  balance_cents: number | null;
  last_import_date: string | null;
  account_identifier: string | null;
}

export interface AccountCreate {
  name: string;
  type: 'CHEQUE' | 'SAVINGS' | 'LOAN';
  institution: string;
  account_identifier?: string;
}

export interface Gap {
  start_date: string;
  end_date: string;
}

export async function listAccounts(): Promise<AccountRead[]> {
  const { data } = await apiClient.get<AccountRead[]>('/api/v1/accounts/');
  return data;
}

export async function createAccount(payload: AccountCreate): Promise<AccountRead> {
  const { data } = await apiClient.post<AccountRead>('/api/v1/accounts/', payload);
  return data;
}

export async function updateAccount(id: string, payload: Partial<AccountRead>): Promise<AccountRead> {
  const { data } = await apiClient.patch<AccountRead>(`/api/v1/accounts/${id}`, payload);
  return data;
}

export async function getAccountGaps(accountId: string): Promise<Gap[]> {
  const { data } = await apiClient.get<Gap[]>(`/api/v1/accounts/${accountId}/gaps`);
  return data;
}

export async function deleteAccount(id: string): Promise<void> {
  await apiClient.delete(`/api/v1/accounts/${id}`);
}
