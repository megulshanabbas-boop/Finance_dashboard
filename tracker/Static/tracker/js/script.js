document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard loaded');
});

// Chart.js initialization (if dashboard data exists)
if (document.getElementById('dashboard-data')) {
    const dashboardData = JSON.parse(
        document.getElementById('dashboard-data').textContent
    );
    console.log('Dashboard data:', dashboardData);
}