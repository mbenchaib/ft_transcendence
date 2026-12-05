import {
  Card,
  CardAction,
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
import { MailCheck } from "lucide-react"
import authService from "../services/authService"

const  variants = {
    forgot: {
        title: "Reset Password",
        description: "Enter the email address associated with your account, and we'll email you a link to reset your password.",
    },

    success: {
        title: "Check your email",
        description: "if an account exists with this email address, you'll receive a password reset link."
    }
}

const ForgotPassword = () => {
    const [form, setForm] = useState({email: ""})
    const [errorMessage, setErrorMessage] = useState('')
    const [state, setState] = useState('forgot')

    const handlePasswordForgot = async (event) => {
        event.preventDefault();
        try {
            await authService.forgotPassword({email: form.email})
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
                    {state === 'success' && <MailCheck />}
                    <CardTitle>{variants[state].title}</CardTitle>
                    <CardDescription className="text-center">
                        {variants[state].description}
                    </CardDescription>
                </CardHeader>
                {state === 'forgot' && (
                    <CardContent>
                        <form id="forgot-form" className="flex flex-col gap-4" onSubmit={handlePasswordForgot}>
                            <FormError message={errorMessage} />

                            <FormInput
                                value={form.email}
                                setForm={setForm}
                                label="Email"
                                type="email"
                                id="email"
                                name="email"
                                placeholder="you@email.com"
                                required
                            />
                        </form>
                    </CardContent>
                )}
                <CardFooter>
                    {state === 'forgot' && <SubmitButton formId="forgot-form" label="Send Reset Link" />}
                    {state === 'success' && <Button className="w-full"><Link to="/login">Back to login</Link></Button>}
                </CardFooter>
            </Card>
        </div>
    )
}

export default ForgotPassword