import { Search } from "lucide-react"
import { Button } from "@/components/ui/button"

import {
  InputGroup,
  InputGroupAddon,
  InputGroupButton,
  InputGroupInput,
  InputGroupText,
  InputGroupTextarea,
} from "@/components/ui/input-group"
import { useState } from "react"


const SearchBar = () => {
    const [input, setInput] = useState('')

    const handleInput = (event) => {
        setInput(event.target.value)
    }

    const handleSearch = (event) => {
        event.preventDefault()
        

    }

    return (
        <form className="flex w-full max-w-md gap-3" onSubmit={handleSearch}>
            <InputGroup className="focus-within:!border-[#E2B93B] focus-within:!ring-[#E2B93B]/20 border border-[#23272E]">
                <InputGroupInput className="text-[#9CA3AF]" placeholder="Search..." value={input} onChange={handleInput} />
                <InputGroupAddon>
                    <Search className="text-[#E2B93B]" />
                </InputGroupAddon>
            </InputGroup>

            <Button className="bg-[#E2B93B] text-[#141619] hover:bg-[#cfa832]">Search</Button>
        </form>
    )
}

export default SearchBar