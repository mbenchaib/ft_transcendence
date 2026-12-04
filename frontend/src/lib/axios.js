import axios from "axios"
import getCookie from "./getCookie"
import getMessage from "./getMessage"


const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL,
    withCredentials: true
})

const csrf = axios.create({
    baseURL: import.meta.env.VITE_API_URL,
    withCredentials: true
})

api.interceptors.request.use(async (config) => {
  let token = getCookie("csrftoken")
  if (!token){
    await csrf.get('/auth/csrf')
    token = getCookie("csrftoken")
  }
  if (token)
    config.headers["X-CSRFToken"] = token
  return (config)
})

api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (import.meta.env.DEV) {
      console.error("API error:", error)
    }

    const err = new Error(getMessage(error))
    err.status = error.response?.status
    return (Promise.reject(err))
  }
)

export default api