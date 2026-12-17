import {
  SidebarMenuItem,
  SidebarMenuButton,
} from "@/components/ui/sidebar"

const SidebarNavItem = ({Icon, item}) => {
    return (
        <SidebarMenuItem>
            <SidebarMenuButton className="group/item text-[#9CA3AF] hover:text-[#F9FAFB] hover:bg-[#2D2816]">
                <Icon className="group-hover/item:text-[#E2B93B]" />
                <p>{item}</p>
            </SidebarMenuButton>
        </SidebarMenuItem>
    )
}

export default SidebarNavItem