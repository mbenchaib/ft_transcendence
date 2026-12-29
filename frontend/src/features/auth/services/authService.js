import api from "../../../lib/axios"

const login = async (credentials) => {
  const response = await api.post('auth/login', credentials)
  return (response.data)
}

const signUp = async (registrationData) => {
  const response = await api.post('/auth/register', registrationData)
  return (response.data)
}

const forgotPassword = async (email) => {
  const response = await api.post('/auth/password/reset/', { email })
  return (response.data)
}

const resetPassword = async (data) => {
  const response = await api.post('/auth/password/reset/confirm/', data)
  return (response.data)
}

export default {
  login: login,
  signUp: signUp,
  forgotPassword: forgotPassword,
  resetPassword: resetPassword
}