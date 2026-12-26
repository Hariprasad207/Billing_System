
import SideBar from '../components/sideBar';
import '../styles/DashboardStyle.css';

function DashboardPage() {
    return (
        <div className="dashboard-container">
            <SideBar />

            <main className="dashboard-content">
                <header>
                    <h1>Dashboard</h1>
                    <p>Welcome to the Pharmacy Billing System</p>
                </header>

                <section>
                    <h2>Recent Activities</h2>
                    <h4>Activity details will be added in a future module.</h4>
                </section>
            </main>
        </div>
    );
}

export default DashboardPage;
