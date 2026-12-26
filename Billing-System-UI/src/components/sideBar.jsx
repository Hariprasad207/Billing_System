import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/useAuth';
function SideBar() {
    const { user, logout } = useAuth();
    const navigate = useNavigate();
    const isOwner = user?.roles?.includes('OWNER');
    async function handleLogout() {
        try {
            await logout();
        } catch {
            // AuthContext clears the local session even if the API request fails.
        }
        navigate('/login', { replace: true });
    }
    return (
        <aside className="sidebar">
            <h2>Billings</h2>
            <div className="sidebar-user">
                <strong>{user?.full_name}</strong>
                <span>{user?.roles?.join(', ')}</span>
            </div>
            <nav>
                <ul>
                    <li>
                        <NavLink to="/" end>
                            Dashboard
                        </NavLink>
                    </li>
                    {isOwner && (
                        <li>
                            <NavLink to="/users">
                                User Management
                            </NavLink>
                        </li>
                    )}
                </ul>
            </nav>
            <button
                type="button"
                className="sidebar-logout"
                onClick={handleLogout}
            >
                Logout
            </button>
        </aside>
    );
}
export default SideBar;
