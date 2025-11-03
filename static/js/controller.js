// controller.js - Main controller for traffic dashboard
// Author: Raokarthik-max
// Date: 2025-10-29 09:25:38 UTC
// Updated with Emergency Vehicle Support

let isRunning = false;
let pollInterval = null;
let frameInterval = null;

const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const scenarioSelect = document.getElementById('scenarioSelect');
const statusIndicator = document.getElementById('statusIndicator');
const statusText = document.getElementById('statusText');

// Canvas elements
const normalCanvas = document.getElementById('normalCanvas');
const aiCanvas = document.getElementById('aiCanvas');
const normalCtx = normalCanvas ? normalCanvas.getContext('2d') : null;
const aiCtx = aiCanvas ? aiCanvas.getContext('2d') : null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard initializing...');
    console.log('Date/Time: 2025-10-29 09:25:38 UTC');
    console.log('User: Raokarthik-max');
    
    // Setup event listeners
    if (startBtn) {
        startBtn.addEventListener('click', startSimulations);
    }
    
    if (stopBtn) {
        stopBtn.addEventListener('click', stopSimulations);
    }
    
    // Emergency toggle visual feedback
    const emergencyToggle = document.getElementById('emergencyToggle');
    if (emergencyToggle) {
        emergencyToggle.addEventListener('change', function() {
            const toggleText = this.parentElement.querySelector('.toggle-text');
            if (this.checked) {
                toggleText.textContent = '🚑 Emergency Vehicles ENABLED';
                toggleText.style.color = '#ff6b00';
                toggleText.style.fontWeight = 'bold';
            } else {
                toggleText.textContent = '🚫 Emergency Vehicles DISABLED';
                toggleText.style.color = '#95a5a6';
                toggleText.style.fontWeight = 'normal';
            }
        });
    }
    
    // Load initial history
    loadHistory();
    
    // Check server health
    checkHealth();
});

async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        console.log('Server health:', data);
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

async function startSimulations() {
    try {
        startBtn.disabled = true;
        stopBtn.disabled = false;
        scenarioSelect.disabled = true;
        
        // Get emergency toggle state
        const emergencyToggle = document.getElementById('emergencyToggle');
        const enableEmergency = emergencyToggle ? emergencyToggle.checked : true;
        
        // Disable toggle during simulation
        if (emergencyToggle) {
            emergencyToggle.disabled = true;
        }
        
        updateStatus('Starting simulations...', 'warning');
        
        const scenario = scenarioSelect.value;
        
        // CREATE PROPER JSON PAYLOAD
        const payload = {
            scenario: scenario,
            enable_emergency: enableEmergency
        };
        
        console.log('Starting simulations with payload:', payload);
        
        const response = await fetch('/api/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            isRunning = true;
            updateStatus(`Running - ${data.total_vehicles} vehicles (${scenario})`, 'success');
            
            // Show sync info
            const syncInfo = document.getElementById('syncInfo');
            const syncMessage = document.getElementById('syncMessage');
            if (syncInfo && syncMessage) {
                const emergencyText = enableEmergency ? '🚑 WITH Emergency Vehicles' : '🚫 NO Emergency Vehicles';
                syncMessage.textContent = `Synchronized Traffic: ${data.total_vehicles} vehicles | Scenario: ${scenario} | ${emergencyText}`;
                syncInfo.style.display = 'block';
            }
            
            // Start polling for updates
            startPolling();
        } else {
            throw new Error(data.message || 'Failed to start simulations');
        }
        
    } catch (error) {
        console.error('Error starting simulations:', error);
        updateStatus('Error: ' + error.message, 'error');
        startBtn.disabled = false;
        stopBtn.disabled = true;
        scenarioSelect.disabled = false;
        
        // Re-enable toggle on error
        const emergencyToggle = document.getElementById('emergencyToggle');
        if (emergencyToggle) {
            emergencyToggle.disabled = false;
        }
    }
}

async function stopSimulations() {
    try {
        updateStatus('Stopping simulations...', 'warning');
        
        const response = await fetch('/api/stop', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            isRunning = false;
            stopPolling();
            
            startBtn.disabled = false;
            stopBtn.disabled = true;
            scenarioSelect.disabled = false;
            
            // Re-enable emergency toggle
            const emergencyToggle = document.getElementById('emergencyToggle');
            if (emergencyToggle) {
                emergencyToggle.disabled = false;
            }
            
            updateStatus('Ready to start', 'idle');
            
            const syncInfo = document.getElementById('syncInfo');
            if (syncInfo) {
                syncInfo.style.display = 'none';
            }
            
            // Reload history after stopping
            loadHistory();
        } else {
            throw new Error(data.message || 'Failed to stop simulations');
        }
        
    } catch (error) {
        console.error('Error stopping simulations:', error);
        updateStatus('Error: ' + error.message, 'error');
    }
}

function startPolling() {
    // Poll metrics every second
    pollInterval = setInterval(updateMetrics, 1000);
    
    // Poll frames for canvas rendering
    frameInterval = setInterval(updateFrames, 100); // 10 FPS
    
    // Initial update
    updateMetrics();
    updateFrames();
}

function stopPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
        pollInterval = null;
    }
    
    if (frameInterval) {
        clearInterval(frameInterval);
        frameInterval = null;
    }
}

async function updateMetrics() {
    try {
        const response = await fetch('/api/metrics');
        const data = await response.json();
        
        if (data.status === 'success') {
            updateMetricsDisplay(data);
            updateVehicleTypeStats(data);
            updateDirectionStats(data);
            updateCharts(data);
            updateComparison(data);
        }
    } catch (error) {
        console.error('Error fetching metrics:', error);
    }
}

function updateMetricsDisplay(data) {
    // Update Normal metrics
    if (data.normal) {
        const normal = data.normal;
        updateElement('normalTime', normal.time_elapsed + 's');
        updateElement('normalTotal', normal.total_vehicles || 0);
        updateElement('normalCrossed', normal.total_crossed || 0);
        updateElement('normalWait', (normal.avg_wait || 0).toFixed(1) + 's');
    }
    
    // Update AI metrics
    if (data.ai) {
        const ai = data.ai;
        updateElement('aiTime', ai.time_elapsed + 's');
        updateElement('aiTotal', ai.total_vehicles || 0);
        updateElement('aiCrossed', ai.total_crossed || 0);
        updateElement('aiWait', (ai.avg_wait || 0).toFixed(1) + 's');
    }
}

// ============================================================================
// VEHICLE TYPE STATISTICS (WITH EMERGENCY SUPPORT)
// ============================================================================
function updateVehicleTypeStats(data) {
    // Update Normal vehicle types
    if (data.normal && data.normal.vehicle_types) {
        updateVehicleTypes('normal', data.normal.vehicle_types, data.normal.total_vehicles || 0);
    }
    
    // Update AI vehicle types
    if (data.ai && data.ai.vehicle_types) {
        updateVehicleTypes('ai', data.ai.vehicle_types, data.ai.total_vehicles || 0);
    }
}

function updateVehicleTypes(mode, types, total) {
    const container = document.getElementById(`${mode}VehicleTypes`);
    if (!container) return;
    
    const vehicleIcons = {
        'car': '🚗',
        'bus': '🚌',
        'truck': '🚚',
        'bike': '🏍️',
        'emergency': '🚑'
    };
    
    const vehicleColors = {
        'car': '#e74c3c',
        'bus': '#3498db',
        'truck': '#2ecc71',
        'bike': '#f39c12',
        'emergency': '#ff6b00'
    };
    
    let html = '';
    
    // Order: car, bus, truck, bike, emergency
    const order = ['car', 'bus', 'truck', 'bike', 'emergency'];
    
    order.forEach(vtype => {
        const count = types[vtype] || 0;
        const percentage = total > 0 ? (count / total * 100) : 0;
        const icon = vehicleIcons[vtype] || '🚗';
        const color = vehicleColors[vtype] || '#7f8c8d';
        const isEmergency = vtype === 'emergency';
        
        html += `<div class="type-row ${isEmergency ? 'emergency-type' : ''}">`;
        html += `<div class="type-icon">${icon}</div>`;
        html += `<div class="type-label ${isEmergency ? 'emergency-label' : ''}" style="color: ${color};">`;
        html += `${vtype.charAt(0).toUpperCase() + vtype.slice(1)}:`;
        html += `</div>`;
        html += `<div class="type-value ${isEmergency ? 'emergency-value' : ''}">${count}</div>`;
        html += `<div class="type-bar">`;
        html += `<div class="type-bar-fill ${isEmergency ? 'emergency-bar' : ''}" style="width: ${percentage}%; background: ${color};"></div>`;
        html += `</div>`;
        html += `</div>`;
    });
    
    container.innerHTML = html;
}

// ============================================================================
// DIRECTION STATISTICS (WITH EMERGENCY INDICATORS)
// ============================================================================
function updateDirectionStats(data) {
    // Update Normal direction stats
    if (data.normal) {
        updateDirections('normal', data.normal);
    }
    
    // Update AI direction stats
    if (data.ai) {
        updateDirections('ai', data.ai);
    }
}

function updateDirections(mode, metrics) {
    const container = document.getElementById(`${mode}DirectionStats`);
    if (!container) return;
    
    const directions = ['Right', 'Down', 'Left', 'Up'];
    const icons = ['→', '↓', '←', '↑'];
    const legCrossed = metrics.leg_crossed || [0, 0, 0, 0];
    const legQueued = metrics.leg_queued || [0, 0, 0, 0];
    const emergencyWaiting = metrics.emergency_waiting || [false, false, false, false];
    
    let html = '';
    
    for (let i = 0; i < 4; i++) {
        const hasEmergency = emergencyWaiting[i];
        
        html += `<div class="stat-row ${hasEmergency ? 'emergency-active' : ''}">`;
        html += `<div class="stat-icon">${icons[i]}</div>`;
        html += `<div class="stat-label">Leg ${i + 1} (${directions[i]})</div>`;
        html += `<div class="stat-value">${legCrossed[i]}</div>`;
        html += `<div class="stat-queued">`;
        html += `Queue: ${legQueued[i]}`;
        if (hasEmergency) {
            html += ` <span style="color: #ff6b00; font-weight: bold;">🚑</span>`;
        }
        html += `</div>`;
        html += `</div>`;
    }
    
    container.innerHTML = html;
}

function updateComparison(data) {
    if (!data.normal || !data.ai) return;
    
    const normalWait = data.normal.avg_wait || 0;
    const aiWait = data.ai.avg_wait || 0;
    const normalCrossed = data.normal.total_crossed || 0;
    const aiCrossed = data.ai.total_crossed || 0;
    
    // Time saved per vehicle
    const timeSaved = normalWait - aiWait;
    updateElement('timeSavedPerVehicle', (timeSaved >= 0 ? '+' : '') + timeSaved.toFixed(1) + 's');
    
    // Throughput difference
    const throughputDiff = aiCrossed - normalCrossed;
    updateElement('throughputDiff', (throughputDiff >= 0 ? '+' : '') + throughputDiff + ' vehicles');
    
    // Efficiency gain
    const efficiencyGain = normalCrossed > 0 ? ((throughputDiff / normalCrossed) * 100) : 0;
    updateElement('efficiencyGain', (efficiencyGain >= 0 ? '+' : '') + efficiencyGain.toFixed(1) + '%');
}

async function updateFrames() {
    try {
        const response = await fetch('/api/frames');
        const data = await response.json();
        
        if (data.status === 'success') {
            renderFrame('normal', data.normal);
            renderFrame('ai', data.ai);
        }
    } catch (error) {
        // Silently fail for frames - not critical
    }
}

function renderFrame(type, frameData) {
    if (!frameData || !frameData.data) return;
    
    const canvas = type === 'normal' ? normalCanvas : aiCanvas;
    const ctx = type === 'normal' ? normalCtx : aiCtx;
    
    if (!canvas || !ctx) return;
    
    try {
        const img = new Image();
        img.onload = function() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        };
        img.src = 'data:image/png;base64,' + frameData.data;
    } catch (error) {
        console.error('Error rendering frame:', error);
    }
}

function updateElement(id, value) {
    const element = document.getElementById(id);
    if (element) {
        element.textContent = value;
    }
}

function updateStatus(message, type) {
    if (statusText) {
        statusText.textContent = message;
    }
    
    if (statusIndicator) {
        statusIndicator.className = 'status-indicator';
        if (type) {
            statusIndicator.classList.add(type);
        }
    }
}

// Manual override functions
function sendOverride(leg, state) {
    fetch('/api/override', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ leg: leg, state: state })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Override response:', data);
        if (data.status === 'success') {
            console.log(`✅ ${data.message}`);
        } else {
            console.error(`❌ ${data.message}`);
        }
    })
    .catch(error => {
        console.error('Override error:', error);
    });
}

// ============================================================================
// CHARTS UPDATE (PLACEHOLDER)
// ============================================================================
function updateCharts(data) {
    // Placeholder for chart updates
    // Implement Chart.js or other charting library here if needed
}

// ============================================================================
// HISTORY MANAGEMENT
// ============================================================================
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (data.status === 'success') {
            displayHistory(data.history);
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function displayHistory(history) {
    const container = document.getElementById('historyTable');
    if (!container) return;
    
    if (!history || history.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #95a5a6; padding: 20px;">No session history yet</p>';
        return;
    }
    
    let html = '<table class="history-table">';
    html += '<thead><tr>';
    html += '<th>Date/Time</th>';
    html += '<th>Scenario</th>';
    html += '<th>Duration</th>';
    html += '<th>Normal Crossed</th>';
    html += '<th>AI Crossed</th>';
    html += '<th>Improvement</th>';
    html += '</tr></thead>';
    html += '<tbody>';
    
    history.forEach(session => {
        const date = new Date(session.timestamp);
        
        // ✅ CUSTOM FORMAT: YYYY-MM-DD HH:MM:SS
        const formatted = date.getFullYear() + '-' +
            String(date.getMonth() + 1).padStart(2, '0') + '-' +
            String(date.getDate()).padStart(2, '0') + ' ' +
            String(date.getHours()).padStart(2, '0') + ':' +
            String(date.getMinutes()).padStart(2, '0') + ':' +
            String(date.getSeconds()).padStart(2, '0');
        
        const improvement = session.ai.total_crossed - session.normal.total_crossed;
        const improvementPercent = session.normal.total_crossed > 0 
            ? ((improvement / session.normal.total_crossed) * 100).toFixed(1)
            : 0;
        
        html += '<tr>';
        html += `<td>${formatted}</td>`;
        html += `<td>${session.scenario}</td>`;
        html += `<td>${session.duration}s</td>`;
        html += `<td>${session.normal.total_crossed}</td>`;
        html += `<td>${session.ai.total_crossed}</td>`;
        html += `<td style="color: ${improvement >= 0 ? '#27ae60' : '#e74c3c'}">`;
        html += `${improvement >= 0 ? '+' : ''}${improvement} (${improvementPercent}%)`;
        html += `</td>`;
        html += '</tr>';
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function confirmClearHistory() {
    const modal = document.getElementById('confirmModal');
    if (modal) {
        modal.style.display = 'block';
    }
}

function closeConfirmModal() {
    const modal = document.getElementById('confirmModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

async function clearHistoryConfirmed() {
    try {
        const response = await fetch('/api/history/clear', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            loadHistory();
            closeConfirmModal();
            console.log('✅ History cleared');
        }
    } catch (error) {
        console.error('Error clearing history:', error);
    }
}

// ============================================================================
// EXPORT FUNCTIONS
// ============================================================================
function exportData(format) {
    window.open(`/api/export/${format}`, '_blank');
}

// ============================================================================
// EVENT HANDLERS
// ============================================================================

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('confirmModal');
    if (event.target === modal) {
        closeConfirmModal();
    }
}

// Handle visibility change (pause/resume polling when tab is hidden)
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        console.log('Tab hidden - continuing background polling');
    } else {
        console.log('Tab visible - resuming normal polling');
        if (isRunning) {
            updateMetrics();
            updateFrames();
        }
    }
});

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

// Format large numbers with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Calculate percentage
function calculatePercentage(part, total) {
    return total > 0 ? ((part / total) * 100).toFixed(1) : 0;
}

// Debug logging
function logDebug(message, data) {
    if (window.DEBUG_MODE) {
        console.log(`[DEBUG] ${message}`, data);
    }
}

console.log('✅ Controller.js loaded successfully');
console.log('📊 Emergency vehicle support: ENABLED');
console.log('⏰ Timestamp format: YYYY-MM-DD HH:MM:SS');