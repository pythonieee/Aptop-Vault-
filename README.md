# 🛡️ Aptos Warranty Vault

A decentralized warranty management system built on the Aptos blockchain. This application allows users to create, manage, verify, and delete digital warranties stored securely on the blockchain.

## 🌟 Features

- **🔐 Blockchain Security**: Warranties stored on Aptos blockchain
- **🎨 Modern Web Interface**: Beautiful, responsive frontend
- **🔑 JWT Authentication**: Secure account-based access
- **📱 Full CRUD Operations**: Create, Read, Update, Delete warranties
- **✅ Warranty Verification**: Verify authenticity of any warranty
- **📊 Dashboard Analytics**: View warranty statistics and insights
- **🗑️ Soft Delete**: Safe warranty deletion with audit trail

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Flask API     │    │   Aptos         │
│   (HTML/CSS/JS) │◄──►│   (Python)      │◄──►│   Blockchain    │
│                 │    │                 │    │   (Move)        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** - [Download Python](https://python.org/downloads/)
- **Aptos CLI** - [Install Aptos CLI](https://aptos.dev/tools/aptos-cli/install-cli/)
- **Git** - [Download Git](https://git-scm.com/downloads)

## 🚀 Quick Start

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd AptosVault
```

### Step 2: Install Python Dependencies

```bash
# Install required packages
pip install flask flask-restful pyjwt requests aptos-sdk

# Or if you have requirements issues, install individually:
python -m pip install flask-restful --force-reinstall
python -m pip install aptos-sdk
```

### Step 3: Set Up Aptos Environment

```bash
# Initialize Aptos account (choose devnet)
aptos init --network devnet

# Fund your account with test tokens
aptos account fund-with-faucet --account default

# Check your account details
aptos config show-profiles
```

### Step 4: Deploy Smart Contract

```bash
# Compile the Move contract
aptos move compile

# Deploy to devnet
aptos move publish
```

### Step 5: Configure Environment Variables

Get your account address from the previous step and set environment variables:

**Windows (PowerShell):**
```powershell
$env:CONTRACT_ADDRESS="YOUR_ACCOUNT_ADDRESS_HERE"
$env:APTOS_PRIVATE_KEY="YOUR_PRIVATE_KEY_HERE"
```

**Windows (CMD):**
```cmd
set CONTRACT_ADDRESS=YOUR_ACCOUNT_ADDRESS_HERE
set APTOS_PRIVATE_KEY=YOUR_PRIVATE_KEY_HERE
```

**Linux/Mac:**
```bash
export CONTRACT_ADDRESS="YOUR_ACCOUNT_ADDRESS_HERE"
export APTOS_PRIVATE_KEY="YOUR_PRIVATE_KEY_HERE"
```

### Step 6: Run the Application

```bash
python app.py
```

The server will start on `http://127.0.0.1:8000`

## 🎯 Usage Guide

### 1. Access the Web Interface

Open your browser and navigate to: `http://127.0.0.1:8000`

### 2. Connect Your Account

1. Click on the **Account** tab
2. Enter your Aptos account address (from Step 3 above)
3. Click **Connect Account**
4. You should see "Account connected successfully!"

### 3. Create a Warranty

1. Go to the **Create Warranty** tab
2. Fill in the warranty details:
   - **Warranty ID**: Unique identifier
   - **Product Name**: Name of the product
   - **Description**: Product description
   - **Purchase Date**: When you bought it
   - **Warranty Expiry**: When warranty expires
   - **Purchase Price**: Price in dollars
   - **Retailer**: Store name
3. Click **Create Warranty**

### 4. View Your Warranties

1. Go to the **Dashboard** tab
2. See all your warranties with status indicators
3. View statistics: Total, Active, Expiring Soon

### 5. Verify a Warranty

1. Go to the **Verify Warranty** tab
2. Enter the account address and warranty ID
3. Click **Verify Warranty**
4. See verification results with warranty details

### 6. Delete a Warranty

1. In the **Dashboard**, find the warranty you want to delete
2. Click the red trash icon 🗑️
3. Confirm the deletion
4. The warranty will be soft-deleted (marked inactive)

## 🔧 API Endpoints

### Authentication
- `POST /auth` - Generate JWT token

### Warranties
- `GET /warranty/<account_address>` - Get all warranties
- `GET /warranty/<account_address>/<warranty_id>` - Get specific warranty
- `POST /warranty/<account_address>` - Create new warranty
- `DELETE /warranty/<account_address>/<warranty_id>` - Delete warranty

### Verification
- `POST /warranty/verify` - Verify warranty authenticity

### System
- `GET /health` - Health check
- `GET /stats` - Platform statistics

## 📁 Project Structure

```
AptosVault/
├── app.py                 # Main Flask application
├── auth.py               # JWT authentication
├── blockchain_service.py # Aptos blockchain integration
├── warranty_service.py   # Business logic
├── cache_manager.py      # Caching system
├── config.py            # Configuration
├── models.py            # Data models
├── utils.py             # Utility functions
├── Move.toml            # Move project config
├── sources/
│   └── warranty_vault.move # Smart contract
├── templates/
│   └── index.html       # Frontend HTML
├── static/
│   ├── style.css        # Frontend styles
│   └── app.js          # Frontend JavaScript
└── data/               # Cache storage
```

## 🧪 Testing

### Test API Endpoints

```bash
# Test basic functionality
python test_api.py

# Test warranty creation
python test_warranty.py

# Test deletion functionality
python test_delete.py
```

### Manual Testing

1. **Health Check**: Visit `http://127.0.0.1:8000/health`
2. **API Info**: Visit `http://127.0.0.1:8000/api`
3. **Frontend**: Visit `http://127.0.0.1:8000`

## 🔍 Troubleshooting

### Common Issues

#### 1. "Module not found" errors
```bash
# Reinstall dependencies
pip install flask flask-restful pyjwt requests aptos-sdk --force-reinstall
```

#### 2. "Connection refused" errors
- Make sure the server is running: `python app.py`
- Check if port 8000 is available: `netstat -ano | findstr :8000`

#### 3. "Aptos CLI not found"
- Install Aptos CLI: Follow [official guide](https://aptos.dev/tools/aptos-cli/install-cli/)
- Verify installation: `aptos --version`

#### 4. Smart contract compilation fails
```bash
# Update Move.toml with your account address
[addresses]
warranty_vault = "YOUR_ACCOUNT_ADDRESS"
```

#### 5. Wallet connection issues
- Ensure you're using the correct account address (66 characters, starts with 0x)
- Check browser console for JavaScript errors (F12)
- Verify server is running and accessible

### Debug Mode

For detailed logging, the app runs in debug mode by default. Check the console output for detailed error messages.

## 🔒 Security Considerations

- **Private Keys**: Never commit private keys to version control
- **Environment Variables**: Use environment variables for sensitive data
- **JWT Tokens**: Tokens expire after 1 hour for security
- **Input Validation**: All inputs are validated on both frontend and backend
- **Soft Deletes**: Warranties are deactivated, not permanently deleted

## 🌐 Network Configuration

### Devnet (Default)
- **Network**: Aptos Devnet
- **Faucet**: Free test tokens available
- **Explorer**: https://explorer.aptoslabs.com/?network=devnet

### Mainnet (Production)
To use mainnet:
1. Change network in `.aptos/config.yaml`
2. Use real APT tokens
3. Update contract addresses

## 📊 Features in Detail

### Dashboard
- **Real-time Stats**: Total, active, and expiring warranties
- **Warranty Cards**: Visual representation with status indicators
- **Quick Actions**: Delete, refresh, and manage warranties

### Warranty Creation
- **Form Validation**: Client and server-side validation
- **Date Handling**: Proper timestamp conversion
- **Price Formatting**: Automatic currency formatting

### Verification System
- **Blockchain Verification**: Checks against on-chain data
- **Status Validation**: Confirms warranty is active and not expired
- **Detailed Results**: Shows all warranty information

### Delete Functionality
- **Soft Delete**: Maintains audit trail
- **Confirmation Dialog**: Prevents accidental deletions
- **Immediate UI Update**: Smooth user experience

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter any issues:

1. Check the troubleshooting section above
2. Review the console logs for error messages
3. Ensure all prerequisites are installed
4. Verify your Aptos account is properly funded

## 🎉 Success Indicators

You'll know everything is working when:

- ✅ Server starts without errors
- ✅ Frontend loads at `http://127.0.0.1:8000`
- ✅ Status shows "Connected to Aptos Network"
- ✅ Account connection succeeds
- ✅ You can create, view, verify, and delete warranties

---

**Happy warranty management! 🛡️**