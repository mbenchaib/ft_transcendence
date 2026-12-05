import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

import { Button } from "@/components/ui/button"
import { useState } from 'react'
import FormInput from "../components/FormInput"
import FormError from "../components/FormError"
import SubmitButton from "../components/SubmitButton"
import { Link } from 'react-router'
import { useSearchParams } from "react-router"
import { ShieldCheck } from "lucide-react"
import authService from "../services/authService"

const  variants = {
    reset: {
        title: "Create a New Password",
        description: "Enter your new password below to reset your account password.",
    },

    success: {
        title: "Password Reset Successful",
        description: "Your password has been updated successfully. You can now log in with your new password."
    }
}

const ResetPassword = () => {
    const [form, setForm] = useState({password: ""})
    const [errorMessage, setErrorMessage] = useState('')
    const [state, setState] = useState('reset')
    const [searchParams] = useSearchParams()


    const handlePasswordReset = async (event) => {
        event.preventDefault();
        try {
            await authService.resetPassword({uid: searchParams.get("uid"), token: searchParams.get("token"), password: form.password})
            setState('success')
        } catch(error) {
            setErrorMessage(error.message)
        }
    }

    return (
        <div className="relative min-h-screen bg-[#F2F0EB] flex items-center justify-center p-4 overflow-hidden">
            <div className="absolute z-0 -top-40 -left-40 h-96 w-96 rounded-full bg-[#C99934]/15" />
            <div className="absolute z-0 -top-33 -left-33 h-99 w-99 border-3 border-[#C99934] rounded-full" />
            <div className="absolute z-0 -bottom-50 -right-50 h-100 w-100 bg-gradient-to-br from-[#C99934] rounded-full" />
            <Card className="w-full max-w-md z-10">
                <CardHeader className="flex flex-col items-center">
                    {state === 'success' && <ShieldCheck />}
                    <CardTitle>{variants[state].title}</CardTitle>
                    <CardDescription className="text-center">
                        {variants[state].description}
                    </CardDescription>
                </CardHeader>
                {state === 'reset' && (
                    <CardContent>
                        <form id="reset-form" className="flex flex-col gap-4" onSubmit={handlePasswordReset}>
                            <FormError message={errorMessage} />

                            <FormInput
                                value={form.password}
                                setForm={setForm}
                                label="New Password"
                                type="password"
                                id="password"
                                name="password"
                                placeholder="Enter your password"
                                minLength={15}
                                maxLength={64}
                                required
                            />
                        </form>
                    </CardContent>
                )}
                <CardFooter>
                    {state === 'reset' && <SubmitButton formId="reset-form" label="Reset Password" />}
                    {state === 'success' && <Button className="w-full"><Link to="/login">Back to login</Link></Button>}
                </CardFooter>
            </Card>
        </div>
    )
}

export default ResetPassword