// API Client Functions for Virtual Career Counselor

const API = {
    // Base configuration
    baseURL: '',
    
    // Authentication
    async register(userData) {
        return await this._post('/register', userData);
    },
    
    async login(credentials) {
        return await this._post('/login', credentials);
    },
    
    logout() {
        window.location.href = '/logout';
    },
    
    // Career Path
    async generateCareerPath(data) {
        return await this._post('/generate_career_path', data);
    },
    
    // Course Recommendations
    async generateRecommendations(data) {
        return await this._post('/generate_recommendations', data);
    },
    
    // Job Market Trends
    async getJobMarketTrends(data) {
        return await this._post('/job_market_trends', data);
    },
    
    // Save/Retrieve
    async saveRecommendation(recommendationId) {
        return await this._post('/save_recommendation', { recommendation_id: recommendationId });
    },
    
    async getSavedItems(type = null, limit = 10) {
        let url = `/get_saved_items?limit=${limit}`;
        if (type) {
            url += `&type=${type}`;
        }
        return await this._get(url);
    },
    
    // Health Check
    async healthCheck() {
        return await this._get('/api/health');
    },
    
    // Private helper methods
    async _get(endpoint) {
        try {
            const response = await fetch(this.baseURL + endpoint, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'same-origin'
            });
            return await response.json();
        } catch (error) {
            console.error('API GET error:', error);
            throw error;
        }
    },
    
    async _post(endpoint, data) {
        try {
            const response = await fetch(this.baseURL + endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'same-origin',
                body: JSON.stringify(data)
            });
            return await response.json();
        } catch (error) {
            console.error('API POST error:', error);
            throw error;
        }
    }
};

