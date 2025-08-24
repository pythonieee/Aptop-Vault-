class WarrantyVaultApp {
    constructor() {
        this.baseURL = 'http://127.0.0.1:8000';
        this.token = localStorage.getItem('authToken');
        this.accountAddress = localStorage.getItem('accountAddress');
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkServerStatus();
        this.loadAccountInfo();
        this.loadDashboard();
    }

    setupEventListeners() {
        // Form submissions
        document.getElementById('createWarrantyForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.createWarranty();
        });

        document.getElementById('verifyWarrantyForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.verifyWarranty();
        });

        document.getElementById('accountForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.connectAccount();
        });
    }

    async checkServerStatus() {
        try {
            console.log('🔍 Checking server status...');
            const response = await fetch(`${this.baseURL}/health`);
            const data = await response.json();
            
            if (data.success) {
                this.updateStatus('connected', 'Connected to Aptos Network');
                console.log('✅ Server connected successfully');
            } else {
                this.updateStatus('error', 'Server Error');
                console.error('❌ Server error:', data);
            }
        } catch (error) {
            this.updateStatus('error', 'Server Offline');
            console.error('❌ Connection failed:', error);
        }
    }

    updateStatus(status, text) {
        const indicator = document.getElementById('statusIndicator');
        const statusText = document.getElementById('statusText');
        
        indicator.className = `status-indicator ${status}`;
        statusText.textContent = text;
    }

    loadAccountInfo() {
        if (this.accountAddress) {
            document.getElementById('accountAddress').value = this.accountAddress;
            document.getElementById('connectedAddress').textContent = this.accountAddress;
            document.getElementById('accountInfo').style.display = 'block';
        }
    }

    async connectAccount() {
        const accountAddress = document.getElementById('accountAddress').value.trim();
        const submitBtn = document.querySelector('#accountForm button[type="submit"]');
        
        console.log('🔗 Attempting to connect account:', accountAddress);
        
        if (!accountAddress.startsWith('0x') || accountAddress.length !== 66) {
            this.showToast('Please enter a valid Aptos account address', 'error');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Connecting...';

        try {
            console.log('📡 Sending auth request...');
            const response = await fetch(`${this.baseURL}/auth`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    account_address: accountAddress
                })
            });

            console.log('📡 Response status:', response.status);
            const data = await response.json();
            console.log('📡 Response data:', data);
            
            if (data.success) {
                this.token = data.data.token;
                this.accountAddress = accountAddress;
                
                localStorage.setItem('authToken', this.token);
                localStorage.setItem('accountAddress', this.accountAddress);
                
                document.getElementById('connectedAddress').textContent = this.accountAddress;
                document.getElementById('accountInfo').style.display = 'block';
                
                this.showToast('Account connected successfully!', 'success');
                this.loadDashboard();
                console.log('✅ Account connected successfully');
            } else {
                this.showToast(data.error || 'Failed to connect account', 'error');
                console.error('❌ Auth failed:', data.error);
            }
        } catch (error) {
            this.showToast('Connection failed. Please check if the server is running.', 'error');
            console.error('❌ Connection error:', error);
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Connect Account';
        }
    }

    async loadDashboard() {
        if (!this.accountAddress || !this.token) {
            console.log('⚠️ No account connected, skipping dashboard load');
            return;
        }

        console.log('📊 Loading dashboard...');
        try {
            const response = await fetch(`${this.baseURL}/warranty/${this.accountAddress}`, {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            const data = await response.json();
            console.log('📊 Warranties data:', data);
            
            if (data.success) {
                this.displayWarranties(data.data || []);
                this.updateStats(data.data || []);
            } else {
                document.getElementById('warrantiesList').innerHTML = 
                    '<div class="loading">No warranties found. Create your first warranty!</div>';
            }

            // Load general stats
            const statsResponse = await fetch(`${this.baseURL}/stats`);
            const statsData = await statsResponse.json();
            
            if (statsData.success) {
                this.updateGeneralStats(statsData.data);
            }
        } catch (error) {
            console.error('❌ Failed to load dashboard:', error);
        }
    }

    displayWarranties(warranties) {
        const container = document.getElementById('warrantiesList');
        
        if (warranties.length === 0) {
            container.innerHTML = '<div class="loading">No warranties found. Create your first warranty!</div>';
            return;
        }

        container.innerHTML = warranties.map(warranty => `
            <div class="warranty-card" id="warranty-${warranty.warranty_id}">
                <div class="warranty-header">
                    <div class="warranty-title">${warranty.product_name}</div>
                    <div class="warranty-actions">
                        <div class="warranty-status ${this.isWarrantyActive(warranty) ? 'active' : 'expired'}">
                            ${this.isWarrantyActive(warranty) ? 'Active' : 'Expired'}
                        </div>
                        <button class="delete-btn" onclick="app.deleteWarranty('${warranty.warranty_id}')" title="Delete Warranty">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="warranty-details">
                    <div><strong>ID:</strong> ${warranty.warranty_id}</div>
                    <div><strong>Purchase Date:</strong> ${new Date(warranty.purchase_date * 1000).toLocaleDateString()}</div>
                    <div><strong>Expiry Date:</strong> ${new Date(warranty.expiry_date * 1000).toLocaleDateString()}</div>
                    <div><strong>Retailer:</strong> ${warranty.retailer}</div>
                    <div><strong>Price:</strong> $${(warranty.purchase_price / 100).toFixed(2)}</div>
                    <div><strong>Description:</strong> ${warranty.description}</div>
                </div>
            </div>
        `).join('');
    }

    updateStats(warranties) {
        const total = warranties.length;
        const active = warranties.filter(w => this.isWarrantyActive(w)).length;
        const expiringSoon = warranties.filter(w => this.isExpiringSoon(w)).length;

        document.getElementById('totalWarranties').textContent = total;
        document.getElementById('activeWarranties').textContent = active;
        document.getElementById('expiringWarranties').textContent = expiringSoon;
    }

    updateGeneralStats(stats) {
        if (stats.total_warranties_created !== undefined) {
            document.getElementById('totalWarranties').textContent = stats.total_warranties_created;
        }
    }

    isWarrantyActive(warranty) {
        const now = Math.floor(Date.now() / 1000);
        return warranty.is_active && warranty.expiry_date > now;
    }

    isExpiringSoon(warranty) {
        const now = Math.floor(Date.now() / 1000);
        const thirtyDaysFromNow = now + (30 * 24 * 60 * 60);
        return warranty.is_active && warranty.expiry_date > now && warranty.expiry_date <= thirtyDaysFromNow;
    }

    async createWarranty() {
        if (!this.accountAddress || !this.token) {
            this.showToast('Please connect your account first', 'error');
            showTab('account');
            return;
        }

        const formData = {
            warranty_id: document.getElementById('warrantyId').value.trim(),
            product_name: document.getElementById('productName').value.trim(),
            description: document.getElementById('description').value.trim(),
            purchase_date: Math.floor(new Date(document.getElementById('purchaseDate').value).getTime() / 1000),
            expiry_date: Math.floor(new Date(document.getElementById('expiryDate').value).getTime() / 1000),
            purchase_price: Math.floor(parseFloat(document.getElementById('purchasePrice').value) * 100),
            retailer: document.getElementById('retailer').value.trim()
        };

        if (formData.expiry_date <= formData.purchase_date) {
            this.showToast('Expiry date must be after purchase date', 'error');
            return;
        }

        console.log('📝 Creating warranty:', formData);

        try {
            const response = await fetch(`${this.baseURL}/warranty/${this.accountAddress}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.token}`
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();
            console.log('📝 Create warranty response:', data);
            
            if (data.success) {
                this.showToast('Warranty created successfully!', 'success');
                document.getElementById('createWarrantyForm').reset();
                this.loadDashboard();
                showTab('dashboard');
            } else {
                this.showToast(data.error || 'Failed to create warranty', 'error');
            }
        } catch (error) {
            this.showToast('Failed to create warranty. Please try again.', 'error');
            console.error('❌ Create warranty error:', error);
        }
    }

    async verifyWarranty() {
        const accountAddress = document.getElementById('verifyAccountAddress').value.trim();
        const warrantyId = document.getElementById('verifyWarrantyId').value.trim();

        if (!accountAddress || !warrantyId) {
            this.showToast('Please fill in all fields', 'error');
            return;
        }

        console.log('🔍 Verifying warranty:', { accountAddress, warrantyId });

        try {
            const response = await fetch(`${this.baseURL}/warranty/verify`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    account_address: accountAddress,
                    warranty_id: warrantyId
                })
            });

            const data = await response.json();
            console.log('🔍 Verify warranty response:', data);
            const resultDiv = document.getElementById('verificationResult');
            
            if (data.success) {
                const warranty = data.data.warranty;
                const isValid = data.data.is_valid;
                
                resultDiv.className = `verification-result ${isValid ? '' : 'invalid'}`;
                resultDiv.innerHTML = `
                    <h3>${isValid ? '✅ Valid Warranty' : '❌ Invalid/Expired Warranty'}</h3>
                    ${warranty ? `
                        <p><strong>Product:</strong> ${warranty.product_name}</p>
                        <p><strong>Purchase Date:</strong> ${new Date(warranty.purchase_date * 1000).toLocaleDateString()}</p>
                        <p><strong>Expiry Date:</strong> ${new Date(warranty.expiry_date * 1000).toLocaleDateString()}</p>
                        <p><strong>Retailer:</strong> ${warranty.retailer}</p>
                        <p><strong>Status:</strong> ${isValid ? 'Active' : 'Expired/Inactive'}</p>
                    ` : '<p>Warranty not found</p>'}
                `;
                resultDiv.style.display = 'block';
            } else {
                resultDiv.className = 'verification-result invalid';
                resultDiv.innerHTML = `<h3>❌ Verification Failed</h3><p>${data.error}</p>`;
                resultDiv.style.display = 'block';
            }
        } catch (error) {
            this.showToast('Verification failed. Please try again.', 'error');
            console.error('❌ Verify warranty error:', error);
        }
    }

    async deleteWarranty(warrantyId) {
        if (!this.accountAddress || !this.token) {
            this.showToast('Please connect your account first', 'error');
            return;
        }

        // Show confirmation dialog
        if (!confirm(`Are you sure you want to delete warranty "${warrantyId}"? This action cannot be undone.`)) {
            return;
        }

        console.log('🗑️ Deleting warranty:', warrantyId);

        try {
            const response = await fetch(`${this.baseURL}/warranty/${this.accountAddress}/${warrantyId}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            const data = await response.json();
            console.log('🗑️ Delete warranty response:', data);
            
            if (data.success) {
                this.showToast('Warranty deleted successfully!', 'success');
                
                // Remove the warranty card from the UI immediately
                const warrantyCard = document.getElementById(`warranty-${warrantyId}`);
                if (warrantyCard) {
                    warrantyCard.style.opacity = '0.5';
                    warrantyCard.style.transform = 'scale(0.95)';
                    setTimeout(() => {
                        warrantyCard.remove();
                    }, 300);
                }
                
                // Reload dashboard to update stats
                setTimeout(() => {
                    this.loadDashboard();
                }, 500);
            } else {
                this.showToast(data.error || 'Failed to delete warranty', 'error');
            }
        } catch (error) {
            this.showToast('Failed to delete warranty. Please try again.', 'error');
            console.error('❌ Delete warranty error:', error);
        }
    }

    showToast(message, type = 'info') {
        const toast = document.getElementById('toast');
        toast.textContent = message;
        toast.className = `toast ${type}`;
        toast.classList.add('show');

        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }
}

function showTab(tabName, clickedButton) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab content
    document.getElementById(tabName).classList.add('active');
    
    // Add active class to clicked tab button
    if (clickedButton) {
        clickedButton.classList.add('active');
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Initializing Aptos Warranty Vault...');
    window.app = new WarrantyVaultApp();
});