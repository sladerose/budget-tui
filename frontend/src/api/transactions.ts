import { apiClient } from './client';

export type TransactionType = 'DEBIT' | 'CREDIT';

export interface TransactionSplitRead {
  id: string;
  category_id: string;
  amount_cents: number;
  memo: string | null;
}

export interface TransactionRead {
  id: string;
  account_id: string;
  category_id: string | null;
  date: string;
  description: string;
  amount_cents: number;
  type: TransactionType;
  splits: TransactionSplitRead[];
}

export interface TransactionUpdate {
  category_id?: string | null;
  description?: string;
  notes?: string;
}

export interface TransactionFilter {
  account_id?: string;
  category_id?: string;
  start_date?: string;
  end_date?: string;
  search?: string;
  limit?: number;
  offset?: number;
}

export const getTransactions = async (filters: TransactionFilter = {}): Promise<TransactionRead[]> => {
  const response = await apiClient.get<TransactionRead[]>('/api/v1/transactions/', { params: filters });
  return response.data;
};

export const updateTransaction = async (id: string, data: TransactionUpdate): Promise<TransactionRead> => {
  const response = await apiClient.patch<TransactionRead>(`/api/v1/transactions/${id}`, data);
  return response.data;
};
