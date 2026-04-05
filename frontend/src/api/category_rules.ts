import { apiClient } from './client';

export interface CategoryRuleRead {
  id: string;
  pattern: string;
  category_id: string;
  priority: number;
}

export interface CategoryRuleCreate {
  pattern: string;
  category_id: string;
  priority: number;
}

export interface CategoryRuleUpdate {
  pattern?: string;
  category_id?: string;
  priority?: number;
}

export interface CategoryRuleCreateResponse {
  rule: CategoryRuleRead;
  categorized_count: number;
}

export const listCategoryRules = async (): Promise<CategoryRuleRead[]> => {
  const response = await apiClient.get<CategoryRuleRead[]>('/api/v1/category-rules/');
  return response.data;
};

export const createCategoryRule = async (data: CategoryRuleCreate): Promise<CategoryRuleCreateResponse> => {
  const response = await apiClient.post<CategoryRuleCreateResponse>('/api/v1/category-rules/', data);
  return response.data;
};

export const updateCategoryRule = async (id: string, data: CategoryRuleUpdate): Promise<CategoryRuleRead> => {
  const response = await apiClient.patch<CategoryRuleRead>(`/api/v1/category-rules/${id}`, data);
  return response.data;
};

export const deleteCategoryRule = async (id: string): Promise<void> => {
  await apiClient.delete(`/api/v1/category-rules/${id}`);
};
