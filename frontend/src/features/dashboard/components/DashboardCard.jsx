import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

const DashboardCard = ({title, description, children}) => {
    return (
        <Card className="bg-[#141619]">
            <CardHeader>
                <CardTitle className="text-[#9CA3AF]">{title}</CardTitle>
                <CardDescription>{description}</CardDescription>
            </CardHeader>

            <CardContent>
                {children}
            </CardContent>
        </Card>
    )
}

export default DashboardCard