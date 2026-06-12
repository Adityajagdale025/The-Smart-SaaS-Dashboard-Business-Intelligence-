document.addEventListener('DOMContentLoaded', function() {
    
    // Load dashboard stats
    if (document.getElementById('totalUsers')) {
        loadStats();
        setInterval(loadStats, 30000);
    }
    
});

function loadStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            if (data.error) return;
            
            document.getElementById('totalUsers').textContent = data.total_users;
            document.getElementById('totalOrders').textContent = data.total_orders;
            document.getElementById('totalSales').textContent = '₹' + data.total_sales.toLocaleString();
            
            const tbody = document.getElementById('ordersTable');
            if (tbody && data.recent_orders) {
                tbody.innerHTML = '';
                
                if (data.recent_orders.length > 0) {
                    data.recent_orders.forEach(order => {
                        const row = document.createElement('tr');
                        const orderId = order._id ? order._id.substring(0, 8) : 'N/A';
                        const date = order.created_at ? new Date(order.created_at).toLocaleDateString() : 'N/A';
                        
                        row.innerHTML = `
                            <td>#${orderId}</td>
                            <td>₹${(order.amount || 0).toLocaleString()}</td>
                            <td><span class="badge badge-${order.status || 'pending'}">${(order.status || 'pending').toUpperCase()}</span></td>
                            <td>${date}</td>
                        `;
                        tbody.appendChild(row);
                    });
                } else {
                    tbody.innerHTML = '<tr><td colspan="4" class="text-center">No orders yet</td></tr>';
                }
            }
        })
        .catch(error => console.error('Error:', error));
}