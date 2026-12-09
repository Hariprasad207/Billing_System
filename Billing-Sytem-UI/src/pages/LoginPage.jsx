import { useState } from 'react'

function LoginPage() {
    const [email, setemail] = useState('');
    const [password, setpassword] = useState('');
    const [showPassword, setshowPassword] = useState(false);

    const handleSubmit = (e) => {
        e.preventDefault();
        console.log('Form submitted by:', email);
    }

    return (
        <div className="login-container">
            <div className="login-form">
                <h2>Welcome to the Login Page</h2>
                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label htmlFor="email" className="form-label">
                            Email
                        </label>
                        <input
                            type="email"
                            id="email"
                            value={email}
                            className="form-input"
                            onChange={(e) => setemail(e.target.value)}
                            required
                        />
                    </div>
                    <div className="form-group">
                        <label htmlFor="password" className="form-label">
                            Password
                        </label>

                        <div className="password-wrapper">
                            <input
                                type={showPassword ? "text" : "password"}
                                id="password"
                                value={password}
                                required
                                className="form-input"
                                onChange={(e) => setpassword(e.target.value)}
                            />

                            <button
                                type="button"
                                className="password-toggle"
                                onClick={() => setshowPassword(!showPassword)}
                            >
                                {showPassword ? "Hide" : "Show"}
                            </button>
                        </div>
                    </div>

                    <button type="submit" className="login-button"
                    >Login</button>
                </form>
            </div>
        </div>
    );
}

export default LoginPage