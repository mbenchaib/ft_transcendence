import AppLayout from "@/components/layout/AppLayout"
import DashboardCard from "../components/DashboardCard"
import CarsByStatusChart from "../components/CarsByStatusChart"
import RevenuePerDayChart from "../components/RevenuePerDayChart"
import OnlineEmployeesCard from "../components/OnlineEmployeesCard"

import ava from "../../../assets/logo_lightMode.png"

const Dashboard = () => {
    return (
        <AppLayout>
            <DashboardCard 
                title="Cars by Status"
                description="Overview of fleet availability and reservation status."
            >
                <CarsByStatusChart />
            </DashboardCard>

            <DashboardCard 
                title="Weekly Revenue"
                description="Daily revenue generated over the last 7 days."
            >
                <RevenuePerDayChart />
            </DashboardCard>

            
            <OnlineEmployeesCard employeeAvatar={ava} name="Mohammed" status="Active" />
        </AppLayout>
    )
}

export default Dashboard