import { Bar, BarChart, XAxis, YAxis, Cell, CartesianGrid, LabelList } from "recharts"
import { ChartContainer, ChartTooltipContent, ChartTooltip } from "@/components/ui/chart"

const chartData = [
    { day: "Mon", revenue: 1200 },
    { day: "Tue", revenue: 1800 },
    { day: "Wed", revenue: 1500 },
    { day: "Thu", revenue: 2400 },
    { day: "Fri", revenue: 2100 },
    { day: "Sat", revenue: 3000 },
    { day: "Sun", revenue: 2600 },
];

const chartConfig = {
    value: {
        label: "Revenue",
        color: "#2563eb",
    }
}

const RevenuePerDayChart = () => {
    return (
        <ChartContainer config={chartConfig}>
            <BarChart data={chartData}>
                <XAxis dataKey="day" axisLine={true} tickLine={false} tick={{ fill: "#9CA3AF", fontSize: 12 }} />
                <YAxis datakey="revenue" axisLine={true} tickLine={false} tick={{ fill: "#9CA3AF", fontSize: 12 }} />
                <CartesianGrid
                    vertical={false}
                    strokeDasharray="3 3"
                />
                <ChartTooltip 
                    cursor={false} 
                    content={<ChartTooltipContent indicator="line" className="bg-[#141619] border-[#2D2816] [&_*]:text-white" />} 
                />
                <Bar dataKey="revenue" fill="var(--color-value)" radius={4} />
            </BarChart>
        </ChartContainer>
    )
}

export default RevenuePerDayChart