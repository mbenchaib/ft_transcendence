import api from "../../../lib/axios"

const getEmployees = async () => {
    const response = await api.get("/api/employees", {params: {page: "1"}})
    return (response.data)
}

export default getEmployees