import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import FilterSelect from "@/components/FilterSelect"
import DataTable from "@/components/DataTable"
import DataTablePagination from "@/components/DataTablePagination"
import { useState, useEffect } from "react"
import getEmployees from "../services/employeeService"

const items = [
    { label: "All accounts", value: "all" },
    { label: "Active accounts", value: "active" },
    { label: "Deactivated accounts", value: "deactivated" },
]

const columns = [
    { key: "name", label: "Employee Name" },
    { key: "email", label: "Email" },
    { key: "phone", label: "Phone Number" },
    { key: "status", label: "Status" }
]

const employees = [
  {
    id: 1,
    name: "Ahmed Benali",
    email: "ahmed@example.com",
    phone: "0612345678",
    status: "Active",
  },
  {
    id: 2,
    name: "Youssef Amrani",
    email: "youssef@example.com",
    phone: "0623456789",
    status: "Active",
  },
  {
    id: 3,
    name: "Omar Alaoui",
    email: "omar@example.com",
    phone: "0634567890",
    status: "Deactivated",
  },
  {
    id: 4,
    name: "Hamza Idrissi",
    email: "hamza@example.com",
    phone: "0645678901",
    status: "Active",
  },
  {
    id: 5,
    name: "Karim Tazi",
    email: "karim@example.com",
    phone: "0656789012",
    status: "Deactivated",
  },
];

const EmployeesContent = () => {
    const fetchEmployees = async () => {
      try {
        const response = await getEmployees()
      } catch(error) {
            // setErrorMessage(error.message)
            console.log("error")
        }
    }

    useEffect(() => {
      fetchEmployees()
    }, [])

    return (
        <main className="flex flex-col gap-2 p-4 md:p-6">
            <header className="flex items-center justify-between text-white">
                <div>
                    <h1 className="text-2xl font-bold text-[#F9FAFB]">Employees</h1>
                    <p className="text-sm mt-1 font-normal text-[#9CA3AF]">Manage your employees and their information.</p>
                </div>
                <Button className="bg-[#E2B93B] text-[#141619] hover:bg-[#cfa832]">+ Add Employee</Button>
            </header>

            <Card className="bg-[#141619]">
                <CardHeader className="flex justify-end">
                        <FilterSelect items={items} defaultValue="all" />
                </CardHeader>
                <CardContent>
                  <DataTable columns={columns} data={employees} />
                </CardContent>
                <CardFooter className="flex justify-end">
                  <DataTablePagination />
                </CardFooter>
            </Card>
        </main>
    )
}

export default EmployeesContent