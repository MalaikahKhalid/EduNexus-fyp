
import api from './axios';

export const sendChatbotMessage = async (question) => {
  const response = await api.post('/api/chatbot/', {
    question: question,
  });

  return response.data.answer;
};
