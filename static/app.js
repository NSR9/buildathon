// API Configuration
const API_URL = window.location.origin;
let currentUser = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    loadStats();
    loadTeams();
});

// Check authentication status
async function checkAuth() {
    const token = localStorage.getItem('token');
    const authSection = document.getElementById('auth-section');
    
    if (token) {
        try {
            const response = await axios.get(`${API_URL}/api/me`, {
                headers: { Authorization: `Bearer ${token}` }
            });
            currentUser = response.data;
            authSection.innerHTML = `
                <span class="text-gray-700">Welcome, ${currentUser.username}!</span>
                <button onclick="logout()" class="bg-red-500 text-white px-4 py-2 rounded">Logout</button>
            `;
        } catch (error) {
            localStorage.removeItem('token');
            showLoginButton();
        }
    } else {
        showLoginButton();
    }
}

function showLoginButton() {
    const authSection = document.getElementById('auth-section');
    authSection.innerHTML = `
        <a href="${API_URL}/auth/discord" class="bg-indigo-600 text-white px-4 py-2 rounded">
            Login with Discord
        </a>
    `;
}

// Handle OAuth callback
if (window.location.pathname === '/auth/success') {
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get('token');
    if (token) {
        localStorage.setItem('token', token);
        window.location.href = '/';
    }
}

// Logout function
function logout() {
    localStorage.removeItem('token');
    currentUser = null;
    window.location.reload();
}

// Load statistics
async function loadStats() {
    try {
        const response = await axios.get(`${API_URL}/api/stats`);
        const stats = response.data;
        
        document.getElementById('stats-section').innerHTML = `
            <div class="bg-white rounded-lg shadow p-4">
                <h3 class="text-sm font-medium text-gray-500">Total Teams</h3>
                <p class="mt-2 text-3xl font-bold">${stats.total_teams}</p>
            </div>
            <div class="bg-white rounded-lg shadow p-4">
                <h3 class="text-sm font-medium text-gray-500">Open Teams</h3>
                <p class="mt-2 text-3xl font-bold">${stats.open_teams}</p>
            </div>
            <div class="bg-white rounded-lg shadow p-4">
                <h3 class="text-sm font-medium text-gray-500">Total Users</h3>
                <p class="mt-2 text-3xl font-bold">${stats.total_users}</p>
            </div>
            <div class="bg-white rounded-lg shadow p-4">
                <h3 class="text-sm font-medium text-gray-500">Pending Applications</h3>
                <p class="mt-2 text-3xl font-bold">${stats.pending_applications}</p>
            </div>
        `;
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

// Load teams
async function loadTeams() {
    try {
        const response = await axios.get(`${API_URL}/api/teams`);
        const teams = response.data;
        
        const teamsGrid = document.getElementById('teams-grid');
        
        if (teams.length === 0) {
            teamsGrid.innerHTML = '<p class="text-gray-500 text-center col-span-3">No teams available yet. Be the first to create one!</p>';
            return;
        }
        
        teamsGrid.innerHTML = teams.map(team => `
            <div class="border rounded-lg p-4 hover:shadow-lg transition-shadow">
                <div class="flex justify-between items-start mb-2">
                    <h3 class="text-lg font-semibold">${team.name}</h3>
                    <span class="px-2 py-1 text-xs rounded ${team.is_open ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}">
                        ${team.is_open ? 'Open' : 'Closed'}
                    </span>
                </div>
                ${team.description ? `<p class="text-gray-600 text-sm mb-3">${team.description}</p>` : ''}
                ${team.tech_stack ? `
                    <div class="mb-3">
                        <div class="flex flex-wrap gap-1">
                            ${team.tech_stack.split(',').slice(0, 3).map(tech => 
                                `<span class="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">${tech.trim()}</span>`
                            ).join('')}
                        </div>
                    </div>
                ` : ''}
                <div class="flex justify-between items-center">
                    <span class="text-sm text-gray-500">
                        ${team.current_member_count}/${team.max_members} members
                    </span>
                    <span class="text-sm text-gray-600">by ${team.owner.username}</span>
                </div>
                ${team.is_open && team.available_slots > 0 ? `
                    <div class="mt-3">
                        <button onclick="showApplyModal(${team.id})" 
                                class="w-full bg-green-500 text-white px-3 py-1 rounded text-sm hover:bg-green-600">
                            Apply to Join
                        </button>
                    </div>
                ` : ''}
            </div>
        `).join('');
    } catch (error) {
        console.error('Failed to load teams:', error);
    }
}

// Create team
document.getElementById('create-team-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    if (!currentUser) {
        alert('Please login to create a team');
        return;
    }
    
    const formData = new FormData(e.target);
    const teamData = {
        name: formData.get('name'),
        description: formData.get('description'),
        project_idea: formData.get('project_idea'),
        tech_stack: formData.get('tech_stack'),
        max_members: parseInt(formData.get('max_members')),
        is_open: true
    };
    
    try {
        await axios.post(`${API_URL}/api/teams`, teamData, {
            headers: { 
                Authorization: `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json'
            }
        });
        
        hideCreateTeamModal();
        loadTeams();
        loadStats();
        alert('Team created successfully!');
    } catch (error) {
        alert('Failed to create team: ' + (error.response?.data?.detail || error.message));
    }
});

// Apply to team
document.getElementById('apply-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    if (!currentUser) {
        alert('Please login to apply to teams');
        return;
    }
    
    const teamId = document.getElementById('apply-team-id').value;
    const formData = new FormData(e.target);
    
    try {
        await axios.post(`${API_URL}/api/applications`, {
            team_id: parseInt(teamId),
            message: formData.get('message')
        }, {
            headers: { 
                Authorization: `Bearer ${localStorage.getItem('token')}`,
                'Content-Type': 'application/json'
            }
        });
        
        hideApplyModal();
        alert('Application submitted successfully!');
    } catch (error) {
        alert('Failed to submit application: ' + (error.response?.data?.detail || error.message));
    }
});

// Modal functions
function showCreateTeamModal() {
    if (!currentUser) {
        alert('Please login to create a team');
        return;
    }
    document.getElementById('create-team-modal').classList.remove('hidden');
}

function hideCreateTeamModal() {
    document.getElementById('create-team-modal').classList.add('hidden');
    document.getElementById('create-team-form').reset();
}

function showApplyModal(teamId) {
    if (!currentUser) {
        alert('Please login to apply to teams');
        return;
    }
    document.getElementById('apply-team-id').value = teamId;
    document.getElementById('apply-modal').classList.remove('hidden');
}

function hideApplyModal() {
    document.getElementById('apply-modal').classList.add('hidden');
    document.getElementById('apply-form').reset();
}