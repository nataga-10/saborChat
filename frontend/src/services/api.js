import axios from 'axios';

// Configurar URL base según el entorno
const API_BASE_URL =
    import.meta.env.VITE_API_URL || 'http://10.157.9.193:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Interceptor para manejar errores
api.interceptors.response.use(
    (response) => response,
    (error) => {
        console.error('API Error:', error.response && error.response.data || error.message);
        return Promise.reject(error);
    }
);

// ============ PRODUCTOS ============
export const getProducts = async() => {
    const response = await api.get('/api/products');
    return response.data;
};

// ============ COMENTARIOS ============
export const createComment = async(commentData) => {
    const response = await api.post('/api/comments', commentData);
    return response.data;
};

export const clearComments = async() => {
    const response = await api.delete('/api/comments/clear');
    return response.data;
};

// ============ ANALYTICS ============
export const getTopProducts = async(limit = 5) => {
    const response = await api.get(`/api/analytics/top-products?limit=${limit}`);
    return response.data;
};

export const getLeastProducts = async(limit = 5) => {
    const response = await api.get(`/api/analytics/least-products?limit=${limit}`);
    return response.data;
};

export const getSentimentDistribution = async() => {
    const response = await api.get('/api/analytics/sentiment');
    return response.data;
};

export const getProductsByAge = async() => {
    const response = await api.get('/api/analytics/by-age');
    return response.data;
};

export const getNegativeComments = async(limit = 10) => {
    const response = await api.get(`/api/analytics/negative-comments?limit=${limit}`);
    return response.data;
};

export const getTrends = async(days = 7) => {
    const response = await api.get(`/api/analytics/trends?days=${days}`);
    return response.data;
};

export const getWordCloud = async() => {
    const response = await api.get('/api/analytics/wordcloud');
    return response.data;
};

export const getSummary = async() => {
    const response = await api.get('/api/analytics/summary');
    return response.data;
};

export default api;