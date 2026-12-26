
import { useCallback, useEffect, useState } from 'react';

import { useAuth } from '../context/useAuth';

import SideBar from '../components/sideBar';

import {
    getUsers,
    createManager,
    updateUser,
    updateUserStatus,
    resetUserPassword,
} from '../api/userApi';

import '../styles/DashboardStyle.css';
import '../styles/UserManagementStyle.css';

function UserManagementPage() {
    const { accessToken } = useAuth();

    const [users, setUsers] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    const [showCreateForm, setShowCreateForm] = useState(false);
    const [editingUser, setEditingUser] = useState(null);
    const [resettingUser, setResettingUser] = useState(null);

    const [newManager, setNewManager] = useState({
        username: '',
        full_name: '',
        password: '',
    });

    const [editedFullName, setEditedFullName] = useState('');
    const [newPassword, setNewPassword] = useState('');

    const loadUsers = useCallback(async () => {
        setIsLoading(true);
        setError('');

        try {
            const data = await getUsers(accessToken);
            setUsers(data);
        } catch (err) {
            setError(err.message || 'Unable to load users.');
        } finally {
            setIsLoading(false);
        }
    }, [accessToken]);

    useEffect(() => {
        if (!accessToken) {
            return;
        }

        let active = true;

        getUsers(accessToken)
            .then((data) => {
                if (active) {
                    setUsers(data);
                    setError('');
                }
            })
            .catch((err) => {
                if (active) {
                    setError(err.message || 'Unable to load users.');
                }
            })
            .finally(() => {
                if (active) {
                    setIsLoading(false);
                }
            });

        return () => {
            active = false;
        };
    }, [accessToken]);

    function clearMessages() {
        setError('');
        setSuccess('');
    }

    async function handleCreateManager(event) {
        event.preventDefault();
        clearMessages();
        setIsSubmitting(true);

        try {
            await createManager(accessToken, {
                username: newManager.username.trim(),
                full_name: newManager.full_name.trim(),
                password: newManager.password,
            });

            setNewManager({
                username: '',
                full_name: '',
                password: '',
            });

            setShowCreateForm(false);
            setSuccess('Manager account created successfully.');
            await loadUsers();
        } catch (err) {
            setError(err.message || 'Unable to create Manager.');
        } finally {
            setIsSubmitting(false);
        }
    }

    function openEditDialog(user) {
        clearMessages();
        setEditingUser(user);
        setEditedFullName(user.full_name);
    }

    async function handleUpdateUser(event) {
        event.preventDefault();
        clearMessages();
        setIsSubmitting(true);

        try {
            await updateUser(
                accessToken,
                editingUser.id,
                editedFullName.trim()
            );

            setEditingUser(null);
            setSuccess('User details updated successfully.');
            await loadUsers();
        } catch (err) {
            setError(err.message || 'Unable to update user.');
        } finally {
            setIsSubmitting(false);
        }
    }

    async function handleStatusChange(user) {
        const action = user.is_active ? 'deactivate' : 'activate';

        const confirmed = window.confirm(
            `Are you sure you want to ${action} ${user.username}?`
        );

        if (!confirmed) {
            return;
        }

        clearMessages();
        setIsSubmitting(true);

        try {
            await updateUserStatus(
                accessToken,
                user.id,
                !user.is_active
            );

            setSuccess(
                `${user.username} has been ${action}d successfully.`
            );

            await loadUsers();
        } catch (err) {
            setError(err.message || `Unable to ${action} user.`);
        } finally {
            setIsSubmitting(false);
        }
    }

    function openResetDialog(user) {
        clearMessages();
        setResettingUser(user);
        setNewPassword('');
    }

    async function handleResetPassword(event) {
        event.preventDefault();
        clearMessages();
        setIsSubmitting(true);

        try {
            await resetUserPassword(
                accessToken,
                resettingUser.id,
                newPassword
            );

            setResettingUser(null);
            setNewPassword('');
            setSuccess(
                `Password reset successfully for ${resettingUser.username}.`
            );
        } catch (err) {
            setError(err.message || 'Unable to reset password.');
        } finally {
            setIsSubmitting(false);
        }
    }

    return (
        <div className="dashboard-container">
            <SideBar />

            <main className="dashboard-content user-management-content">
                <header className="user-management-header">
                    <div>
                        <h1>User Management</h1>
                        <p>Create and manage Manager accounts.</p>
                    </div>

                    <button
                        type="button"
                        className="primary-action-button"
                        onClick={() => {
                            clearMessages();
                            setShowCreateForm((current) => !current);
                            setEditingUser(null);
                            setResettingUser(null);
                        }}
                    >
                        {showCreateForm ? 'Cancel' : '+ Add Manager'}
                    </button>
                </header>

                {error && (
                    <div className="user-alert user-alert-error" role="alert">
                        {error}
                    </div>
                )}

                {success && (
                    <div className="user-alert user-alert-success" role="status">
                        {success}
                    </div>
                )}

                {showCreateForm && (
                    <section className="user-form-card">
                        <h2>Create Manager Account</h2>

                        <form onSubmit={handleCreateManager}>
                            <div className="user-form-grid">
                                <label>
                                    Username
                                    <input
                                        type="text"
                                        minLength={3}
                                        maxLength={50}
                                        autoComplete="off"
                                        required
                                        value={newManager.username}
                                        onChange={(event) =>
                                            setNewManager({
                                                ...newManager,
                                                username: event.target.value,
                                            })
                                        }
                                    />
                                </label>

                                <label>
                                    Full Name
                                    <input
                                        type="text"
                                        maxLength={150}
                                        required
                                        value={newManager.full_name}
                                        onChange={(event) =>
                                            setNewManager({
                                                ...newManager,
                                                full_name: event.target.value,
                                            })
                                        }
                                    />
                                </label>

                                <label className="full-width-field">
                                    Initial Password
                                    <input
                                        type="password"
                                        minLength={12}
                                        maxLength={256}
                                        autoComplete="new-password"
                                        required
                                        value={newManager.password}
                                        onChange={(event) =>
                                            setNewManager({
                                                ...newManager,
                                                password: event.target.value,
                                            })
                                        }
                                    />
                                    <small>Minimum 12 characters.</small>
                                </label>
                            </div>

                            <div className="user-form-actions">
                                <button
                                    type="submit"
                                    className="primary-action-button"
                                    disabled={isSubmitting}
                                >
                                    {isSubmitting ? 'Creating...' : 'Create Manager'}
                                </button>

                                <button
                                    type="button"
                                    className="secondary-action-button"
                                    onClick={() => setShowCreateForm(false)}
                                    disabled={isSubmitting}
                                >
                                    Cancel
                                </button>
                            </div>
                        </form>
                    </section>
                )}

                {editingUser && (
                    <section className="user-form-card">
                        <h2>Edit User: {editingUser.username}</h2>

                        <form onSubmit={handleUpdateUser}>
                            <label>
                                Full Name
                                <input
                                    type="text"
                                    maxLength={150}
                                    required
                                    value={editedFullName}
                                    onChange={(event) =>
                                        setEditedFullName(event.target.value)
                                    }
                                />
                            </label>

                            <div className="user-form-actions">
                                <button
                                    type="submit"
                                    className="primary-action-button"
                                    disabled={isSubmitting}
                                >
                                    {isSubmitting ? 'Saving...' : 'Save Changes'}
                                </button>

                                <button
                                    type="button"
                                    className="secondary-action-button"
                                    onClick={() => setEditingUser(null)}
                                    disabled={isSubmitting}
                                >
                                    Cancel
                                </button>
                            </div>
                        </form>
                    </section>
                )}

                {resettingUser && (
                    <section className="user-form-card">
                        <h2>Reset Password: {resettingUser.username}</h2>

                        <form onSubmit={handleResetPassword}>
                            <label>
                                New Password
                                <input
                                    type="password"
                                    minLength={12}
                                    maxLength={256}
                                    autoComplete="new-password"
                                    required
                                    value={newPassword}
                                    onChange={(event) =>
                                        setNewPassword(event.target.value)
                                    }
                                />
                                <small>Minimum 12 characters.</small>
                            </label>

                            <div className="user-form-actions">
                                <button
                                    type="submit"
                                    className="primary-action-button"
                                    disabled={isSubmitting}
                                >
                                    {isSubmitting ? 'Resetting...' : 'Reset Password'}
                                </button>

                                <button
                                    type="button"
                                    className="secondary-action-button"
                                    onClick={() => {
                                        setResettingUser(null);
                                        setNewPassword('');
                                    }}
                                    disabled={isSubmitting}
                                >
                                    Cancel
                                </button>
                            </div>
                        </form>
                    </section>
                )}

                <section className="users-table-card">
                    <div className="users-table-heading">
                        <div>
                            <h2>System Users</h2>
                            <p>{users.length} account(s)</p>
                        </div>

                        <button
                            type="button"
                            className="secondary-action-button"
                            onClick={loadUsers}
                            disabled={isLoading || isSubmitting}
                        >
                            Refresh
                        </button>
                    </div>

                    {isLoading ? (
                        <p className="table-message">Loading users...</p>
                    ) : users.length === 0 ? (
                        <p className="table-message">No users found.</p>
                    ) : (
                        <div className="users-table-wrapper">
                            <table className="users-table">
                                <thead>
                                    <tr>
                                        <th>Username</th>
                                        <th>Full Name</th>
                                        <th>Role</th>
                                        <th>Status</th>
                                        <th>Last Login</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {users.map((user) => {
                                        const isOwner = user.roles.includes('OWNER');

                                        return (
                                            <tr key={user.id}>
                                                <td>{user.username}</td>
                                                <td>{user.full_name}</td>
                                                <td>
                                                    {user.roles.join(', ') || '—'}
                                                </td>
                                                <td>
                                                    <span
                                                        className={
                                                            user.is_active
                                                                ? 'status-active'
                                                                : 'status-inactive'
                                                        }
                                                    >
                                                        {user.is_active
                                                            ? 'Active'
                                                            : 'Inactive'}
                                                    </span>
                                                </td>
                                                <td>
                                                    {user.last_login_at
                                                        ? new Date(
                                                            user.last_login_at
                                                        ).toLocaleString()
                                                        : 'Never'}
                                                </td>
                                                <td>
                                                    {isOwner ? (
                                                        <span className="protected-user-label">
                                                            Protected
                                                        </span>
                                                    ) : (
                                                        <div className="user-row-actions">
                                                            <button
                                                                type="button"
                                                                onClick={() =>
                                                                    openEditDialog(user)
                                                                }
                                                                disabled={isSubmitting}
                                                            >
                                                                Edit
                                                            </button>

                                                            <button
                                                                type="button"
                                                                onClick={() =>
                                                                    openResetDialog(user)
                                                                }
                                                                disabled={isSubmitting}
                                                            >
                                                                Reset Password
                                                            </button>

                                                            <button
                                                                type="button"
                                                                className={
                                                                    user.is_active
                                                                        ? 'danger-action'
                                                                        : 'activate-action'
                                                                }
                                                                onClick={() =>
                                                                    handleStatusChange(user)
                                                                }
                                                                disabled={isSubmitting}
                                                            >
                                                                {user.is_active
                                                                    ? 'Deactivate'
                                                                    : 'Activate'}
                                                            </button>
                                                        </div>
                                                    )}
                                                </td>
                                            </tr>
                                        );
                                    })}
                                </tbody>
                            </table>
                        </div>
                    )}
                </section>
            </main>
        </div>
    );
}

export default UserManagementPage;
