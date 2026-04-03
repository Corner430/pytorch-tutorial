async function fetchTutorials() {
    try {
        const response = await fetch('/api/tutorials');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        return data.tutorials;
    } catch (error) {
        console.error('Failed to fetch tutorials:', error);
        throw error;
    }
}

function groupByCategory(tutorials) {
    const groups = {};
    tutorials.forEach(tutorial => {
        if (!groups[tutorial.category]) {
            groups[tutorial.category] = [];
        }
        groups[tutorial.category].push(tutorial);
    });
    return groups;
}

function renderTutorials(tutorials) {
    const app = document.getElementById('app');
    
    if (!tutorials || tutorials.length === 0) {
        app.innerHTML = '<p class="loading">No tutorials available.</p>';
        return;
    }

    const grouped = groupByCategory(tutorials);
    const categoryOrder = ['basics', 'intermediate', 'advanced', 'utils'];
    
    let html = '';
    categoryOrder.forEach(category => {
        const items = grouped[category];
        if (!items || items.length === 0) return;
        
        html += `
            <div class="category">
                <h2>${category.charAt(0).toUpperCase() + category.slice(1)}</h2>
                <div class="tutorials">
                    ${items.map(item => `
                        <div class="tutorial-card">
                            <a href="${item.path}">${item.name}</a>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    });
    
    app.innerHTML = html;
}

function renderError(message) {
    const app = document.getElementById('app');
    app.innerHTML = `<div class="error">Failed to load tutorials: ${message}</div>`;
}

async function init() {
    try {
        const tutorials = await fetchTutorials();
        renderTutorials(tutorials);
    } catch (error) {
        renderError(error.message);
    }
}

document.addEventListener('DOMContentLoaded', init);
