import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarHeader,
  SidebarGroupLabel,
  SidebarMenu
} from "@/components/ui/sidebar"

import { 
  LayoutDashboard, 
  UsersRound, 
  ContactRound,
  CarFront,
  CalendarDays,
  MessageSquareWarning,
  Settings,
  UserRound
} from "lucide-react"
import Logo from "@/assets/logo_lightMode.png"
import Profile from "./Profile"
import SidebarNavItem from "./SidebarNavItem"

const AppSidebar = () => {
  return (
    <Sidebar>
      <SidebarHeader className="relative after:content-[''] after:absolute after:bottom-0 after:left-4 after:right-4 after:h-px after:bg-[#23272E] px-4 py-5"> 
            <img
                src={Logo}
                alt="Miftah"
            />
      </SidebarHeader>

      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel className="text-[#8E94A0] font-semibold">OVERVIEW</SidebarGroupLabel>
          <SidebarMenu>
            <SidebarNavItem Icon={LayoutDashboard} item="Dashboard" />
          </SidebarMenu>
        </SidebarGroup>

        <SidebarGroup>
          <SidebarGroupLabel className="text-[#8E94A0] font-semibold">MANAGMENT</SidebarGroupLabel>
          <SidebarMenu className="gap-2">
            <SidebarNavItem Icon={ContactRound} item="Employees" />
            <SidebarNavItem Icon={UsersRound} item="Customers" />
            <SidebarNavItem Icon={CarFront} item="Cars" />
            <SidebarNavItem Icon={CalendarDays} item="Reservation" />
            <SidebarNavItem Icon={MessageSquareWarning} item="Complaints" />
          </SidebarMenu>
        </SidebarGroup>
      </SidebarContent>

      <SidebarFooter>
        <Profile avatar={Logo} name="Mohammed" email="gdsdgsdgsdg" />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar