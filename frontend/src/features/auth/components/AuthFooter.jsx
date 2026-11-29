import { Link } from 'react-router'

const AuthFooter = () => {
    return (
        <footer className="px-12">
            <div className="flex justify-evenly py-6 px-6 border-t border-[#d8d4ca]">
                <p className="text-xs font-normal text-[#6B6258]">© 2026 Our CRM</p>
                <Link className="text-xs font-normal text-[#6B6258]" to="/privacy-policy">Privacy Policy</Link>
                <Link className="text-xs font-normal text-[#6B6258]" to="/terms">Terms of Service</Link>
            </div>
        </footer>
    )
}

export default AuthFooter