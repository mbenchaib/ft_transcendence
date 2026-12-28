import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectLabel,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

const FilterSelect = ({items, defaultValue}) => {
    return (
        <Select items={items} defaultValue={defaultValue}>
            <SelectTrigger className="w-[180px] border border-[#23272E]">
                <SelectValue className="text-[#9CA3AF]" />
            </SelectTrigger>
            <SelectContent className="text-[#9CA3AF] bg-[#141619]">
                <SelectGroup>
                {items.map((item) => (
                    <SelectItem className="focus:text-[#F9FAFB] focus:bg-[#2D2816] not-data-[variant=destructive]:focus:**:text-[#F9FAFB]" key={item.value} value={item.value}>
                    {item.label}
                    </SelectItem>
                ))}
                </SelectGroup>
            </SelectContent>
        </Select>
    )
}

export default FilterSelect