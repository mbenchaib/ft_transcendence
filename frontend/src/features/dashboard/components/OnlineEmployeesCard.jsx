import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

import { Avatar, AvatarFallback, AvatarImage, AvatarBadge } from "@/components/ui/avatar"

const OnlineEmployeesCard = ({employeeAvatar, name, status}) => {
    return (
        <Card className="flex flex-col bg-[#141619]">
            <CardHeader className="flex flex-col items-center">
                <CardTitle className="text-[#9CA3AF]">
                    <Avatar className="size-20">
                        <AvatarImage src={employeeAvatar} />
                        <AvatarFallback>CN</AvatarFallback>
                        <AvatarBadge className="bg-green-500" />
                    </Avatar>
                </CardTitle>
                <CardDescription className="text-sm">{name}</CardDescription>
            </CardHeader>

            <CardContent className="flex items-center gap-2 bg-green-100/10 rounded-md">
                <span className="size-2 rounded-full bg-green-500" />
                <span className="text-xs text-green-600">{status}</span>
            </CardContent>
        </Card>
    )
}

export default OnlineEmployeesCard