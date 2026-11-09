import api from './axios';

export const createInquiry = async (data) => {
  const response = await api.post('/api/inquiries/', data);
  return response.data;
};

export const listInquiries = async () => {
  const response = await api.get('/api/inquiries/');
  return response.data;
};

export const updateInquiry = async (id, data) => {
  const response = await api.patch(`/api/inquiries/${id}/`, data);
  return response.data;
};

export const deleteInquiry = async (id) => {
  const response = await api.delete(`/api/inquiries/${id}/`);
  return response.data;
};