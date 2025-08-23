"""
Deployment script for the warranty vault smart contract
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Add parent directory to path to import our modules
sys.path.append(str(Path(__file__).parent.parent))

from config import Config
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

def check_aptos_cli():
    """Check if Aptos CLI is installed"""
    try:
        version = run_command("aptos --version")
        logger.info(f"Aptos CLI found: {version}")
        return True
    except:
        logger.error("Aptos CLI not found. Please install it first.")
        return False

def initialize_aptos_config():
    """Initialize Aptos configuration"""
    try:
        # Check if .aptos directory exists
        aptos_dir = Path.home() / '.aptos'
        if not aptos_dir.exists():
            logger.info("Initializing Aptos CLI configuration...")
            run_command("aptos init --network devnet")
        else:
            logger.info("Aptos CLI already configured")
        
        return True
    except Exception as e:
        logger.error(f"Failed to initialize Aptos config: {str(e)}")
        return False

def compile_contract():
    """Compile the Move smart contract"""
    try:
        logger.info("Compiling Move contract...")
        result = run_command("aptos move compile")
        logger.info("Contract compiled successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to compile contract: {str(e)}")
        return False

def deploy_contract():
    """Deploy the smart contract to Aptos"""
    try:
        logger.info("Deploying contract to Aptos devnet...")
        
        # Deploy the contract
        result = run_command("aptos move publish --named-addresses warranty_vault=default")
        logger.info("Contract deployed successfully")
        
        # Extract deployment information
        logger.info("Deployment result:")
        logger.info(result)
        
        return True
    except Exception as e:
        logger.error(f"Failed to deploy contract: {str(e)}")
        return False

def get_account_info():
    """Get account information"""
    try:
        logger.info("Getting account information...")
        
        # Get account address
        address_result = run_command("aptos account lookup-address")
        account_address = address_result.strip()
        
        # Get account balance
        balance_result = run_command(f"aptos account balance --account {account_address}")
        
        logger.info(f"Account Address: {account_address}")
        logger.info(f"Account Balance: {balance_result}")
        
        return {
            'address': account_address,
            'balance': balance_result
        }
    except Exception as e:
        logger.error(f"Failed to get account info: {str(e)}")
        return None

def fund_account():
    """Fund account from faucet (devnet only)"""
    try:
        logger.info("Funding account from faucet...")
        result = run_command("aptos account fund-with-faucet")
        logger.info("Account funded successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to fund account: {str(e)}")
        return False

def test_contract():
    """Run Move tests"""
    try:
        logger.info("Running Move tests...")
        result = run_command("aptos move test")
        logger.info("Tests passed successfully")
        logger.info(result)
        return True
    except Exception as e:
        logger.error(f"Tests failed: {str(e)}")
        return False

def save_deployment_info(account_info):
    """Save deployment information to file"""
    try:
        deployment_info = {
            'contract_address': account_info['address'],
            'network': 'devnet',
            'deployed_at': '',
            'account_balance': account_info['balance']
        }
        
        # Save to deployment.json
        with open('deployment.json', 'w') as f:
            json.dump(deployment_info, f, indent=2)
        
        logger.info("Deployment info saved to deployment.json")
        
        # Print environment variables
        print("\n" + "="*50)
        print("DEPLOYMENT SUCCESSFUL!")
        print("="*50)
        print(f"Contract Address: {account_info['address']}")
        print(f"Network: devnet")
        print("\nSet these environment variables:")
        print(f"export CONTRACT_ADDRESS={account_info['address']}")
        print(f"export APTOS_NODE_URL=https://fullnode.devnet.aptoslabs.com/v1")
        print("="*50)
        
        return True
    except Exception as e:
        logger.error(f"Failed to save deployment info: {str(e)}")
        return False

def main():
    """Main deployment function"""
    logger.info("Starting warranty vault deployment...")
    
    # Step 1: Check prerequisites
    if not check_aptos_cli():
        return False
    
    # Step 2: Initialize Aptos configuration
    if not initialize_aptos_config():
        return False
    
    # Step 3: Get account info and fund if needed
    account_info = get_account_info()
    if not account_info:
        return False
    
    # Step 4: Fund account if balance is low
    if "0" in account_info['balance']:
        if not fund_account():
            logger.warning("Failed to fund account, continuing anyway...")
    
    # Step 5: Compile contract
    if not compile_contract():
        return False
    
    # Step 6: Test contract
    if not test_contract():
        logger.warning("Tests failed, but continuing with deployment...")
    
    # Step 7: Deploy contract
    if not deploy_contract():
        return False
    
    # Step 8: Get updated account info
    final_account_info = get_account_info()
    if not final_account_info:
        final_account_info = account_info
    
    # Step 9: Save deployment information
    if not save_deployment_info(final_account_info):
        return False
    
    logger.info("Deployment completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
