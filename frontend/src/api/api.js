import axios from 'axios'

const axiosInstance = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 岗位相关 API
export const positionApi = {
  getAll: () => axiosInstance.get('/positions'),
  getPage: (page, size) => axiosInstance.get(`/positions/page?page=${page}&size=${size}`),
  getById: (id) => axiosInstance.get(`/positions/${id}`),
  search: (name) => axiosInstance.get(`/positions/search?name=${name}`),
  getByLevel: (level) => axiosInstance.get(`/positions/level/${level}`),
  getByCity: (city) => axiosInstance.get(`/positions/city/${city}`),
  getBySkill: (skill) => axiosInstance.get(`/positions/skill/${skill}`),
  getStats: () => axiosInstance.get('/positions/stats'),
  recommend: (params) => axiosInstance.get('/positions/recommend', { params }),
  getCareerPath: (positionId) => axiosInstance.get(`/positions/career-path?positionId=${positionId}`),
  create: (data) => axiosInstance.post('/positions', data),
  update: (id, data) => axiosInstance.put(`/positions/${id}`, data),
  delete: (id) => axiosInstance.delete(`/positions/${id}`)
}

// 技能相关 API
export const skillApi = {
  getAll: () => axiosInstance.get('/skills'),
  getPage: (page, size) => axiosInstance.get(`/skills/page?page=${page}&size=${size}`),
  getById: (id) => axiosInstance.get(`/skills/${id}`),
  search: (name) => axiosInstance.get(`/skills/search?name=${name}`),
  getFrequency: (limit) => axiosInstance.get(`/skills/frequency?limit=${limit}`),
  getStats: () => axiosInstance.get('/skills/stats'),
  create: (data) => axiosInstance.post('/skills', data),
  update: (id, data) => axiosInstance.put(`/skills/${id}`, data),
  delete: (id) => axiosInstance.delete(`/skills/${id}`)
}

// 城市相关 API
export const cityApi = {
  getAll: () => axiosInstance.get('/cities'),
  getPage: (page, size) => axiosInstance.get(`/cities/page?page=${page}&size=${size}`),
  getById: (id) => axiosInstance.get(`/cities/${id}`),
  search: (name) => axiosInstance.get(`/cities/search?name=${name}`),
  getStats: () => axiosInstance.get('/cities/stats'),
  create: (data) => axiosInstance.post('/cities', data),
  update: (id, data) => axiosInstance.put(`/cities/${id}`, data),
  delete: (id) => axiosInstance.delete(`/cities/${id}`)
}

// 公司相关 API
export const companyApi = {
  getAll: () => axiosInstance.get('/companies'),
  getPage: (page, size) => axiosInstance.get(`/companies/page?page=${page}&size=${size}`),
  getById: (id) => axiosInstance.get(`/companies/${id}`),
  search: (name) => axiosInstance.get(`/companies/search?name=${name}`),
  getByIndustry: (industry) => axiosInstance.get(`/companies/industry?industry=${industry}`),
  getStats: (limit) => axiosInstance.get(`/companies/stats?limit=${limit}`),
  create: (data) => axiosInstance.post('/companies', data),
  update: (id, data) => axiosInstance.put(`/companies/${id}`, data),
  delete: (id) => axiosInstance.delete(`/companies/${id}`)
}