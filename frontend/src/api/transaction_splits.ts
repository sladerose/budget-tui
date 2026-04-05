import { apiClient } from './client';
import type { TransactionSplitRead } from './transactions';

export interface TransactionSplitCreate {
  category_id: string;
  amount_cents: number;
  memo?: string;
}

export const replaceSplits = async (
  transactionId: string,
  splits: TransactionSplitCreate[]
): Promise<TransactionSplitRead[]> => {
  const response = await apiClient.put<TransactionSplitRead[]>(
    `/api/v1/transactions/${transactionId}/splits`,
    splits
  );
  return response.data;
};

export const deleteSplit = async (
  transactionId: string,
  splitId: string
): Promise<void> => {
  await apiClient.delete(`/api/v1/transactions/${transactionId}/splits/${splitId}`);
};
