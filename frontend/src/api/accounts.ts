import { apiClient } from './client';

export interface AccountRead {
  id: string;
  name: string;
  type: 'CHEQUE' | 'SAVINGS' | 'LOAN';
  institution: string;
  balance_cents: number | null;
  last_import_date: string | null;
}

export interface AccountCreate {
  name: string;
  type: 'CHEQUE' | 'SAVINGS' | 'LOAN';
  institution: string;
}

export async function listAccounts(): Promise<AccountRead[]> {
  const { data } = await apiClient.get<AccountRead[]>('/api/v1/accounts/');
  return data;
}

export async function createAccount(payload: AccountCreate): Promise<AccountRead> {
  const { data } = await apiClient.post<AccountRead>('/api/v1/accounts/', payload);
  return data;
}

export async function deleteAccount(id: string): Promise<void> {
  await apiClient.delete(`/api/v1/accounts/${id}`);
}
