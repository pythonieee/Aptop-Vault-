"""
Initialize Aptos development environment
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from utils import logger

def run_command(command, cwd=None):
    """Run shell command and return result"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {command}")
        logger.error(f"Error: {e.stderr}")
        raise

def check_dependencies():
    """Check if required dependencies are installed"""
    dependencies = {
        'aptos': 'aptos --version',
        'curl': 'curl --version',
        'python3': 'python3 --version'
    }
    
    missing = []
    for dep, cmd in dependencies.items():
        try:
            result = run_command(cmd)
            logger.info(f"✓ {dep}: {result.split()[0] if result else 'Found'}")
        except:
            logger.error(f"✗ {dep}: Not found")
            missing.append(dep)
    
    if missing:
        logger.error(f"Missing dependencies: {', '.join(missing)}")
        return False
    
    return True

def install_aptos_cli():
    """Install Aptos CLI if not present"""
    try:
        run_command("aptos --version")
        logger.info("Aptos CLI already installed")
        return True
    except:
        logger.info("Installing Aptos CLI...")
        
        # Try to install via the official script
        try:
            install_script = "curl -fsSL https://aptos.dev/scripts/install_cli.sh | bash"
            run_command(install_script)
            logger.info("Aptos CLI installed successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to install Aptos CLI: {str(e)}")
            logger.info("Please install Aptos CLI manually:")
            logger.info("Visit: https://aptos.dev/tools/aptos-cli/install-cli/")
            return False

def initialize_aptos_profile():
    """Initialize Aptos profile for development"""
    try:
        logger.info("Initializing Aptos profile...")
        
        # Check if already initialized
        aptos_config = Path.home() / '.aptos' / 'config.yaml'
        if aptos_config.exists():
            logger.info("Aptos profile already exists")
            return True
        
        # Initialize new profile
        init_command = "aptos init --network devnet --assume-yes"
        result = run_command(init_command)
        
        logger.info("Aptos profile initialized successfully")
        logger.info(result)
        
        return True
    except Exception as e:
        logger.error(f"Failed to initialize Aptos profile: {str(e)}")
        return False

def create_test_account():
    """Create and fund a test account"""
    try:
        logger.info("Setting up test account...")
        
        # Get account address
        address_result = run_command("aptos account lookup-address")
        account_address = address_result.strip()
        
        logger.info(f"Account address: {account_address}")
        
        # Fund account from faucet
        logger.info("Funding account from faucet...")
        fund_result = run_command("aptos account fund-with-faucet")
        logger.info("Account funded successfully")
        
        # Check balance
        balance_result = run_command(f"aptos account balance --account {account_address}")
        logger.info(f"Account balance: {balance_result}")
        
        return {
            'address': account_address,
            'balance': balance_result
        }
        
    except Exception as e:
        logger.error(f"Failed to create test account: {str(e)}")
        return None

def setup_move_project():
    """Setup Move project structure if needed"""
    try:
        # Check if Move.toml exists
        move_toml = Path('Move.toml')
        if move_toml.exists():
            logger.info("Move project already configured")
            return True
        
        logger.info("Setting up Move project...")
        
        # The Move.toml should already exist from our generated files
        # Just verify the project structure
        required_dirs = ['sources']
        for dir_name in required_dirs:
            dir_path = Path(dir_name)
            if not dir_path.exists():
                dir_path.mkdir(exist_ok=True)
                logger.info(f"Created directory: {dir_name}")
        
        return True
    except Exception as e:
        logger.error(f"Failed to setup Move project: {str(e)}")
        return False

def verify_setup():
    """Verify the development setup"""
    try:
        logger.info("Verifying setup...")
        
        # Check Aptos CLI
        version = run_command("aptos --version")
        logger.info(f"✓ Aptos CLI: {version}")
        
        # Check account
        address = run_command("aptos account lookup-address")
        logger.info(f"✓ Account: {address}")
        
        # Check balance
        balance = run_command(f"aptos account balance --account {address}")
        logger.info(f"✓ Balance: {balance}")
        
        # Try to compile Move project
        try:
            compile_result = run_command("aptos move compile")
            logger.info("✓ Move compilation successful")
        except Exception as e:
            logger.warning(f"⚠ Move compilation failed: {str(e)}")
        
        return True
    except Exception as e:
        logger.error(f"Setup verification failed: {str(e)}")
        return False

def create_env_file(account_info):
    """Create .env file with configuration"""
    try:
        env_content = f"""# Aptos Warranty Vault Configuration
APTOS_NODE_URL=https://fullnode.devnet.aptoslabs.com/v1
APTOS_FAUCET_URL=https://faucet.devnet.aptoslabs.com
CONTRACT_ADDRESS={account_info['address']}
APTOS_PRIVATE_KEY=

# Flask Configuration
DEBUG=True
SECRET_KEY=warranty-vault-development-key

# Cache Configuration
CACHE_EXPIRY_HOURS=24

# JWT Configuration
JWT_SECRET_KEY=jwt-development-key
JWT_EXPIRATION_HOURS=1
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        logger.info("Created .env file with configuration")
        
        print("\n" + "="*60)
        print("ENVIRONMENT SETUP COMPLETE!")
        print("="*60)
        print(f"Account Address: {account_info['address']}")
        print(f"Balance: {account_info['balance']}")
        print("\nNext steps:")
        print("1. Update APTOS_PRIVATE_KEY in .env file if needed")
        print("2. Run 'python scripts/deploy.py' to deploy the contract")
        print("3. Run 'python app.py' to start the Flask server")
        print("="*60)
        
        return True
    except Exception as e:
        logger.error(f"Failed to create .env file: {str(e)}")
        return False

def main():
    """Main initialization function"""
    logger.info("Initializing Aptos development environment...")
    
    # Step 1: Check dependencies
    logger.info("Step 1: Checking dependencies...")
    if not check_dependencies():
        # Try to install Aptos CLI if missing
        if not install_aptos_cli():
            return False
    
    # Step 2: Initialize Aptos profile
    logger.info("Step 2: Initializing Aptos profile...")
    if not initialize_aptos_profile():
        return False
    
    # Step 3: Setup Move project
    logger.info("Step 3: Setting up Move project...")
    if not setup_move_project():
        return False
    
    # Step 4: Create and fund test account
    logger.info("Step 4: Setting up test account...")
    account_info = create_test_account()
    if not account_info:
        return False
    
    # Step 5: Verify setup
    logger.info("Step 5: Verifying setup...")
    if not verify_setup():
        return False
    
    # Step 6: Create environment configuration
    logger.info("Step 6: Creating environment configuration...")
    if not create_env_file(account_info):
        return False
    
    logger.info("Initialization completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
