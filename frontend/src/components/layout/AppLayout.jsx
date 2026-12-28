import AppSidebar from "@/components/layout/AppSidebar"
import { SidebarProvider } from "@/components/ui/sidebar"
import SearchBar from "./SearchBar"
import { SidebarTrigger } from "@/components/ui/sidebar";

const AppLayout = ({children}) => {
    return (
        <SidebarProvider>
            <AppSidebar />
            <div className="min-h-screen flex-1 bg-[#0E1012]">
                <header className="flex py-4 px-5 items-center gap-3 border-b-2 border-[#23272E] bg-[#141619]">
                    <SidebarTrigger className="size-8 text-[#9CA3AF] border border-[#23272E] hover:text-[#E2B93B] hover:bg-[#2D2816]" />
                    <SearchBar />
                </header>
                {children}

            </div>
        </SidebarProvider>
    )
}

export default AppLayout