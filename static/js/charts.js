// charts.js - Simplified chart management (2 charts only) + EMERGENCY SUPPORT
// Author: Raokarthik-max
// Date: 2025-10-29 10:05:14 UTC

let waitTimeChart = null;
let crossedChart = null;

// Data storage
const chartData = {
    labels: [],
    normalWait: [],
    aiWait: [],
    normalCrossed: [],
    aiCrossed: []
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('========================================');
    console.log('Charts initializing...');
    console.log('Date/Time: 2025-10-29 10:05:14 UTC');
    console.log('User: Raokarthik-max');
    console.log('========================================');
    
    setTimeout(() => {
        initializeCharts();
    }, 100);
});

function initializeCharts() {
    console.log('Initializing charts...');
    
    // Wait Time Comparison Chart
    const waitTimeCtx = document.getElementById('waitTimeChart');
    if (waitTimeCtx) {
        waitTimeChart = new Chart(waitTimeCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    {
                        label: 'Fixed Timer',
                        data: [],
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        pointRadius: 0,
                        pointHoverRadius: 6
                    },
                    {
                        label: 'AI Adaptive',
                        data: [],
                        borderColor: '#27ae60',
                        backgroundColor: 'rgba(46, 204, 113, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        pointRadius: 0,
                        pointHoverRadius: 6
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 2,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                        labels: {
                            font: { size: 12, weight: 'bold' },
                            usePointStyle: true
                        }
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Wait Time (seconds)',
                            font: { size: 12, weight: 'bold' }
                        },
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Time Elapsed',
                            font: { size: 12, weight: 'bold' }
                        },
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
        console.log('✅ Wait Time Chart initialized');
    }

    // Vehicles Crossed Chart
    const crossedCtx = document.getElementById('crossedChart');
    if (crossedCtx) {
        crossedChart = new Chart(crossedCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    {
                        label: 'Fixed Timer',
                        data: [],
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.2)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointRadius: 0,
                        pointHoverRadius: 6
                    },
                    {
                        label: 'AI Adaptive',
                        data: [],
                        borderColor: '#27ae60',
                        backgroundColor: 'rgba(46, 204, 113, 0.2)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointRadius: 0,
                        pointHoverRadius: 6
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 2,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                        labels: {
                            font: { size: 12, weight: 'bold' },
                            usePointStyle: true
                        }
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Vehicles',
                            font: { size: 12, weight: 'bold' }
                        },
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Time Elapsed',
                            font: { size: 12, weight: 'bold' }
                        },
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
        console.log('✅ Crossed Chart initialized');
    }
}

function updateCharts(data) {
    if (!data.normal || !data.ai) {
        console.warn('Cannot update charts: missing data');
        return;
    }

    const timeLabel = data.normal.time_elapsed + 's';
    
    // Only update every 2 seconds
    if (chartData.labels.length > 0 && 
        chartData.labels[chartData.labels.length - 1] === timeLabel) {
        return;
    }
    
    // Add new data point
    chartData.labels.push(timeLabel);
    chartData.normalWait.push(data.normal.avg_wait || 0);
    chartData.aiWait.push(data.ai.avg_wait || 0);
    chartData.normalCrossed.push(data.normal.total_crossed || 0);
    chartData.aiCrossed.push(data.ai.total_crossed || 0);
    
    // Keep only last 60 data points
    const maxPoints = 60;
    if (chartData.labels.length > maxPoints) {
        chartData.labels.shift();
        chartData.normalWait.shift();
        chartData.aiWait.shift();
        chartData.normalCrossed.shift();
        chartData.aiCrossed.shift();
    }
    
    // Update charts
    if (waitTimeChart) {
        waitTimeChart.data.labels = [...chartData.labels];
        waitTimeChart.data.datasets[0].data = [...chartData.normalWait];
        waitTimeChart.data.datasets[1].data = [...chartData.aiWait];
        waitTimeChart.update('none');
    }

    if (crossedChart) {
        crossedChart.data.labels = [...chartData.labels];
        crossedChart.data.datasets[0].data = [...chartData.normalCrossed];
        crossedChart.data.datasets[1].data = [...chartData.aiCrossed];
        crossedChart.update('none');
    }
    
    // Update vehicle statistics
    updateVehicleStats(data);
}

// ============================================================================
// VEHICLE STATISTICS (WITH EMERGENCY SUPPORT)
// ============================================================================
function updateVehicleStats(data) {
    console.log('[STATS] Updating vehicle statistics with emergency support...');
    
    if (!data || !data.normal || !data.ai) {
        console.error('[STATS] Invalid data received');
        return;
    }
    
    // ✅ UPDATE NORMAL STATS (INCLUDING EMERGENCY)
    const normalLegs = data.normal.leg_crossed || [0, 0, 0, 0];
    const normalQueued = data.normal.leg_queued || [0, 0, 0, 0];
    const normalTypes = data.normal.vehicle_types || {car: 0, bus: 0, truck: 0, bike: 0, emergency: 0};
    
    // Update direction stats for Normal
    for (let i = 0; i < 4; i++) {
        const legElement = document.getElementById(`normalLeg${i}`);
        const queueElement = document.getElementById(`normalQueue${i}`);
        
        if (legElement) legElement.textContent = normalLegs[i];
        if (queueElement) queueElement.textContent = `(${normalQueued[i]} waiting)`;
    }
    
    // Update type stats for Normal (INCLUDING EMERGENCY)
    const normalTotal = (normalTypes.car + normalTypes.bus + normalTypes.truck + normalTypes.bike + normalTypes.emergency) || 1;
    
    const normalCarsEl = document.getElementById('normalCars');
    const normalBusesEl = document.getElementById('normalBuses');
    const normalTrucksEl = document.getElementById('normalTrucks');
    const normalBikesEl = document.getElementById('normalBikes');
    const normalEmergencyEl = document.getElementById('normalEmergency');
    
    if (normalCarsEl) normalCarsEl.textContent = normalTypes.car || 0;
    if (normalBusesEl) normalBusesEl.textContent = normalTypes.bus || 0;
    if (normalTrucksEl) normalTrucksEl.textContent = normalTypes.truck || 0;
    if (normalBikesEl) normalBikesEl.textContent = normalTypes.bike || 0;
    if (normalEmergencyEl) normalEmergencyEl.textContent = normalTypes.emergency || 0;
    
    // Update bars for Normal (INCLUDING EMERGENCY)
    const normalCarsBar = document.getElementById('normalCarsBar');
    const normalBusesBar = document.getElementById('normalBusesBar');
    const normalTrucksBar = document.getElementById('normalTrucksBar');
    const normalBikesBar = document.getElementById('normalBikesBar');
    const normalEmergencyBar = document.getElementById('normalEmergencyBar');
    
    if (normalCarsBar) normalCarsBar.style.width = ((normalTypes.car / normalTotal) * 100) + '%';
    if (normalBusesBar) normalBusesBar.style.width = ((normalTypes.bus / normalTotal) * 100) + '%';
    if (normalTrucksBar) normalTrucksBar.style.width = ((normalTypes.truck / normalTotal) * 100) + '%';
    if (normalBikesBar) normalBikesBar.style.width = ((normalTypes.bike / normalTotal) * 100) + '%';
    if (normalEmergencyBar) normalEmergencyBar.style.width = ((normalTypes.emergency / normalTotal) * 100) + '%';
    
    // ✅ UPDATE AI STATS (INCLUDING EMERGENCY)
    const aiLegs = data.ai.leg_crossed || [0, 0, 0, 0];
    const aiQueued = data.ai.leg_queued || [0, 0, 0, 0];
    const aiTypes = data.ai.vehicle_types || {car: 0, bus: 0, truck: 0, bike: 0, emergency: 0};
    
    // Update direction stats for AI
    for (let i = 0; i < 4; i++) {
        const legElement = document.getElementById(`aiLeg${i}`);
        const queueElement = document.getElementById(`aiQueue${i}`);
        
        if (legElement) legElement.textContent = aiLegs[i];
        if (queueElement) queueElement.textContent = `(${aiQueued[i]} waiting)`;
    }
    
    // Update type stats for AI (INCLUDING EMERGENCY)
    const aiTotal = (aiTypes.car + aiTypes.bus + aiTypes.truck + aiTypes.bike + aiTypes.emergency) || 1;
    
    const aiCarsEl = document.getElementById('aiCars');
    const aiBusesEl = document.getElementById('aiBuses');
    const aiTrucksEl = document.getElementById('aiTrucks');
    const aiBikesEl = document.getElementById('aiBikes');
    const aiEmergencyEl = document.getElementById('aiEmergency');
    
    if (aiCarsEl) aiCarsEl.textContent = aiTypes.car || 0;
    if (aiBusesEl) aiBusesEl.textContent = aiTypes.bus || 0;
    if (aiTrucksEl) aiTrucksEl.textContent = aiTypes.truck || 0;
    if (aiBikesEl) aiBikesEl.textContent = aiTypes.bike || 0;
    if (aiEmergencyEl) aiEmergencyEl.textContent = aiTypes.emergency || 0;
    
    // Update bars for AI (INCLUDING EMERGENCY)
    const aiCarsBar = document.getElementById('aiCarsBar');
    const aiBusesBar = document.getElementById('aiBusesBar');
    const aiTrucksBar = document.getElementById('aiTrucksBar');
    const aiBikesBar = document.getElementById('aiBikesBar');
    const aiEmergencyBar = document.getElementById('aiEmergencyBar');
    
    if (aiCarsBar) aiCarsBar.style.width = ((aiTypes.car / aiTotal) * 100) + '%';
    if (aiBusesBar) aiBusesBar.style.width = ((aiTypes.bus / aiTotal) * 100) + '%';
    if (aiTrucksBar) aiTrucksBar.style.width = ((aiTypes.truck / aiTotal) * 100) + '%';
    if (aiBikesBar) aiBikesBar.style.width = ((aiTypes.bike / aiTotal) * 100) + '%';
    if (aiEmergencyBar) aiEmergencyBar.style.width = ((aiTypes.emergency / aiTotal) * 100) + '%';
    
    console.log('[STATS] ✅ Vehicle statistics updated (including emergency)');
    console.log('[STATS] Normal emergency:', normalTypes.emergency);
    console.log('[STATS] AI emergency:', aiTypes.emergency);
}

function resetCharts() {
    console.log('========================================');
    console.log('Resetting all charts and stats...');
    console.log('Date/Time: 2025-10-29 10:05:14 UTC');
    console.log('User: Raokarthik-max');
    console.log('========================================');
    
    // Clear all data
    chartData.labels = [];
    chartData.normalWait = [];
    chartData.aiWait = [];
    chartData.normalCrossed = [];
    chartData.aiCrossed = [];
    
    // Reset charts
    if (waitTimeChart) {
        waitTimeChart.data.labels = [];
        waitTimeChart.data.datasets[0].data = [];
        waitTimeChart.data.datasets[1].data = [];
        waitTimeChart.update();
        console.log('✅ Wait Time Chart reset');
    }

    if (crossedChart) {
        crossedChart.data.labels = [];
        crossedChart.data.datasets[0].data = [];
        crossedChart.data.datasets[1].data = [];
        crossedChart.update();
        console.log('✅ Crossed Chart reset');
    }
    
    // Reset stats display
    for (let i = 0; i < 4; i++) {
        const normalLeg = document.getElementById(`normalLeg${i}`);
        const normalQueue = document.getElementById(`normalQueue${i}`);
        const aiLeg = document.getElementById(`aiLeg${i}`);
        const aiQueue = document.getElementById(`aiQueue${i}`);
        
        if (normalLeg) normalLeg.textContent = '0';
        if (normalQueue) normalQueue.textContent = '(0 waiting)';
        if (aiLeg) aiLeg.textContent = '0';
        if (aiQueue) aiQueue.textContent = '(0 waiting)';
    }
    
    // Reset vehicle type stats (INCLUDING EMERGENCY)
    ['normalCars', 'normalBuses', 'normalTrucks', 'normalBikes', 'normalEmergency',
     'aiCars', 'aiBuses', 'aiTrucks', 'aiBikes', 'aiEmergency'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.textContent = '0';
    });
    
    ['normalCarsBar', 'normalBusesBar', 'normalTrucksBar', 'normalBikesBar', 'normalEmergencyBar',
     'aiCarsBar', 'aiBusesBar', 'aiTrucksBar', 'aiBikesBar', 'aiEmergencyBar'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.style.width = '0%';
    });
    
    console.log('✅ Vehicle statistics reset (including emergency)');
    console.log('========================================');
    console.log('All charts and stats reset successfully');
    console.log('========================================');
}

console.log('✅ Charts.js loaded with emergency vehicle support');