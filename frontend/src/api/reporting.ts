import { apiClient } from './client';

export interface BudgetVsActual {
  category_id: string;
  category_name: string;
  budget_cents: number;
  actual_cents: number;
  variance_cents: number;
}

export interface IncomeVsExpenses {
  month: string;
  income_cents: number;
  expenses_cents: number;
  net_savings_cents: number;
}

export interface SpendingTrend {
  month: string;
  amount_cents: number;
}

export interface NetWorthPoint {
  month: string;
  assets_cents: number;
  liabilities_cents: number;
  net_worth_cents: number;
}

export const getBudgetVsActual = async (month: string): Promise<BudgetVsActual[]> => {
  const response = await apiClient.get<BudgetVsActual[]>('/api/v1/reporting/budget-vs-actual', {
    params: { month },
  });
  return response.data;
};

export const getIncomeVsExpenses = async (month: string): Promise<IncomeVsExpenses> => {
  const response = await apiClient.get<IncomeVsExpenses>('/api/v1/reporting/income-vs-expenses', {
    params: { month },
  });
  return response.data;
};

export const getSpendingTrends = async (categoryId: string, months: number = 6): Promise<SpendingTrend[]> => {
  const response = await apiClient.get<SpendingTrend[]>('/api/v1/reporting/spending-trends', {
    params: { category_id: categoryId, months },
  });
  return response.data;
};

export const getNetWorthHistory = async (months: number = 12): Promise<NetWorthPoint[]> => {
  const response = await apiClient.get<NetWorthPoint[]>('/api/v1/reporting/net-worth-history', {
    params: { months },
  });
  return response.data;
};

export const getCashFlowHistory = async (months: number = 12): Promise<IncomeVsExpenses[]> => {
  const response = await apiClient.get<IncomeVsExpenses[]>('/api/v1/reporting/cash-flow-history', {
    params: { months },
  });
  return response.data;
};
