import { apiClient } from './client';

export interface CategoryRead {
  id: string;
  name: string;
}

export interface CategoryCreate {
  name: string;
}

export const getCategories = async (): Promise<CategoryRead[]> => {
  const response = await apiClient.get<CategoryRead[]>('/api/v1/categories/');
  return response.data;
};

export const createCategory = async (data: CategoryCreate): Promise<CategoryRead> => {
  const response = await apiClient.post<CategoryRead>('/api/v1/categories/', data);
  return response.data;
};
