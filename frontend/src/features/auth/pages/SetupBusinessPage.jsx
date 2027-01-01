import AuthLayout from '../components/AuthLayout'
import FormInput from '../components/FormInput'
import SubmitButton from '../components/SubmitButton'
import Footer from '../components/CardFooter'
import Intro from '../components/CardIntro'
import authService from '../services/authService'
import FormError from '../components/FormError'
import { useState } from 'react'

const SetupForm = () => {
    const initialState = {
        firstName: "",
        lastName: "",
        email: "",
        password: ""
    }

    const [form, setForm] = useState(initialState)
    const [errorMessage, setErrorMessage] = useState('')

    const handleSetup = async (event) => {
        event.preventDefault()
        try {
            await authService.signUp({
                first_name: form.firstName,
                last_name: form.lastName,
                email: form.email,
                password: form.password
            })
        } catch(error) {
            setErrorMessage(error.message)
        }
    }

    return (
        <form className="flex flex-col gap-4" onSubmit={handleSetup}>
            <FormError message={errorMessage} />

            <FormInput
                value={form.firstName}
                setForm={setForm}
                label="First name"
                type="text"
                id="firstName"
                name="firstName"
                placeholder="Enter your first name"
                required
            />

            <FormInput
                value={form.lastName}
                setForm={setForm}
                label="Last name"
                type="text"
                id="lastName"
                name="lastName"
                placeholder="Enter your last name"
                required
            />

            <FormInput
                value={form.email}
                setForm={setForm}
                label="Business email"
                type="email"
                id="email"
                name="email"
                placeholder="you@company.com"
                required
            />

            <FormInput
                value={form.password}
                setForm={setForm}
                label="Password"
                type="password"
                id="password"
                name="password"
                placeholder="Enter your password"
                minLength={15}
                maxLength={64}
                required
            />

            <SubmitButton label="Create my Workspace" />
        </form>
    )
}

const SetupBusinessPage = () => {
    return (
        <AuthLayout>
            <Intro title="Start Your Engine" description="Create a CRM workspace for your rental car business." />
            <SetupForm />
            <Footer message="Already have a workspace?" linkText="Log in instead" link="/login" />
        </AuthLayout>
    )
}

export default SetupBusinessPage