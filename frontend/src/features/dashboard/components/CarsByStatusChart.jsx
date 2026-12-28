import { Bar, BarChart, XAxis, Cell, CartesianGrid, LabelList } from "recharts"
import { ChartContainer, ChartTooltipContent, ChartTooltip } from "@/components/ui/chart"

const chartData = [
  { status:"available", count: 18 },
  { status:"reserved", count: 10 },
  { status:"unavailable", count: 5 },
]

const chartConfig = {
    value: {
        label: "Cars",
        color: "#2563eb",
    }
}

const CarsByStatusChart = () => {
    return (
        <ChartContainer config={chartConfig}>
            <BarChart data={chartData}>
                <XAxis dataKey="status" axisLine={false} tickLine={false} tick={{ fill: "#9CA3AF", fontSize: 12 }} />
                <ChartTooltip 
                    cursor={false} 
                    content={<ChartTooltipContent indicator="line" className="bg-[#141619] border-[#2D2816] [&_*]:text-white" />} 
                />
                <Bar dataKey="count" fill="var(--color-value)" radius={4}>
                    <Cell fill="#E2B93B" />
                    <Cell fill="#60A5FA" />
                    <Cell fill="#F87171" />
                </Bar>
            </BarChart>
        </ChartContainer>
    )
}

export default CarsByStatusChart