import '../styles/DashboardStyle.css'

function DashboardPage() {
    return (
        <div className="dashboard-container">
            <aside className="sidebar">
                <h2>Billings</h2>
                <nav>
                    <ul>
                        <li><a href="#">Home</a></li>
                        <li><a href="#">Invoices</a></li>
                        <li><a href="#">Payments</a></li>
                        <li><a href="#">Reports</a></li>
                        <li><a href="#">Settings</a></li>
                    </ul>
                </nav>
            </aside>

            <main className="dashboard-content">
                <header>
                    <h1>Dashboard</h1>
                    <p>Welcome to the Billing System</p>
                </header>

                <section>
                    <h2>Recent Activities</h2>
                    <h4>Future we add the details</h4>
                </section>
            </main>
        </div>
    );
}

export default DashboardPage;