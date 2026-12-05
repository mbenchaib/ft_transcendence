const getMessage = (error) => {
    const status = error.response?.status
    const data = error.response?.data

    if (!status) return ("Can't reach the server. Check your connection.")

    if (status >= 500) return ("Something went wrong, try again later.")

    if (typeof data?.error === "string") return (data.error)
    
    return ("Something went wrong.")
}

export default getMessage
