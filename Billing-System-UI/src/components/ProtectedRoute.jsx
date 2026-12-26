
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/useAuth';

function ProtectedRoute({ children, allowedRoles }) {
    const { user, isAuthenticated, isLoading } = useAuth();

    if (isLoading) {
        return <p>Loading...</p>;
    }

    if (!isAuthenticated) {
        return <Navigate to="/login" replace />;
    }

    if (
        allowedRoles &&
        !user?.roles?.some((role) => allowedRoles.includes(role))
    ) {
        return <Navigate to="/" replace />;
    }

    return children;
}

export default ProtectedRoute;
