import {
  Alert,
  AlertDescription,
} from "@/components/ui/alert"

import { AlertCircleIcon } from "lucide-react"

const FormError = ({message}) => {
    if (message === '')
        return (null)
    return (
        <Alert variant="destructive">
            <AlertCircleIcon />
            <AlertDescription><p>{message}</p></AlertDescription>
        </Alert>
    )
}

export default FormError
