import { apiClient } from './client';

export interface BudgetRead {
  id: string;
  category_id: string;
  amount_cents: number;
  month: string;
}

export interface BudgetUpdate {
  category_id: string;
  amount_cents: number;
  month: string;
}

export const getBudgets = async (month: string): Promise<BudgetRead[]> => {
  const response = await apiClient.get<BudgetRead[]>('/api/v1/budgets/', {
    params: { month },
  });
  return response.data;
};

export const upsertBudget = async (data: BudgetUpdate): Promise<BudgetRead> => {
  const response = await apiClient.put<BudgetRead>('/api/v1/budgets/', data);
  return response.data;
};
