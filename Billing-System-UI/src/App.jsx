
import {
    BrowserRouter,
    Navigate,
    Route,
    Routes,
} from 'react-router-dom';

import './styles/App.css';

import Login from './pages/LoginPage';
import Dashboard from './pages/DashboardPage';
import ProtectedRoute from './components/ProtectedRoute';

import UserManagementPage from './pages/UserManagementPage';

function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/login" element={<Login />} />

                <Route
                    path="/"
                    element={
                        <ProtectedRoute>
                            <Dashboard />
                        </ProtectedRoute>
                    }
                />

                <Route
                path="/users"
                element={
                    <ProtectedRoute allowedRoles={['OWNER']}>
                        <UserManagementPage />
                    </ProtectedRoute>
                }
                />

                <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
        </BrowserRouter>
    );
}

export default App;
