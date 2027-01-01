import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

const DataTable = ({columns, data}) => {
    return (
        <Table>
            <TableHeader>
                <TableRow>
                    {columns.map((column) =>
                        <TableHead key={column.key}>
                            {column.label}
                        </TableHead>
                    )}
                </TableRow>
            </TableHeader>
            <TableBody>
                {data.map((item) => 
                    <TableRow key={item.id}>
                        {columns.map((column) =>
                            <TableCell key={column.key}>
                                {item[column.key]}
                            </TableCell>
                        )}
                    </TableRow>
                )}
            </TableBody>
        </Table>
    )
}

export default DataTable