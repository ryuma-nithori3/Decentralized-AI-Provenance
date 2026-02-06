import hashlib
import os
from web3 import Web3
from datetime import datetime

# --- CONFIGURATION ---
# 1. Paste your Contract Address here (Same as before)
CONTRACT_ADDRESS = "0xCd6f4B53d71E154dAC70a80424c5E0e1777cfD3D"

# 2. Connect to Sepolia (We use the public node that worked for you)
rpc_url = "https://ethereum-sepolia.publicnode.com"
web3 = Web3(Web3.HTTPProvider(rpc_url))

if not web3.is_connected():
    print("❌ Failed to connect to Blockchain.")
    exit()

# --- SMART CONTRACT SETUP ---
# We need to tell Python how to "Read" the registry
contract_abi = [
    {
        "inputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
        "name": "registry",
        "outputs": [
            {"internalType": "address", "name": "creator", "type": "address"},
            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
            {"internalType": "string", "name": "modelName", "type": "string"},
            {"internalType": "string", "name": "metadataURI", "type": "string"},
            {"internalType": "bool", "name": "exists", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

contract = web3.eth.contract(address=CONTRACT_ADDRESS, abi=contract_abi)

# --- THE VERIFICATION LOGIC ---
def verify_file(filename):
    print(f"\n🕵️‍♀️  Inspecting file: {filename}...")
    
    if not os.path.exists(filename):
        print("❌ File not found!")
        return

    # 1. Calculate the Hash (Fingerprint)
    with open(filename, "rb") as f:
        bytes_data = f.read()
        image_hash = hashlib.sha256(bytes_data).hexdigest()
        image_hash_bytes = bytes.fromhex(image_hash)

    print(f"🔹 File Fingerprint: 0x{image_hash}")
    print("☁️  Querying Blockchain Registry...")

    # 2. Ask the Blockchain
    # We call the 'registry' mapping with our hash
    record = contract.functions.registry(image_hash_bytes).call()
    
    # The record comes back as a list: [creator_address, timestamp, model_name, uri, exists_boolean]
    is_registered = record[4] # The boolean at index 4

    if is_registered:
        print("-" * 40)
        print("✅ GENUINE IMAGE VERIFIED")
        print("-" * 40)
        print(f"📅 Registered On: {datetime.fromtimestamp(record[1])}")
        print(f"🤖 AI Model Used: {record[2]}")
        print(f"👤 Creator Wallet: {record[0]}")
        print("-" * 40)
    else:
        print("❌ WARNING: UNREGISTERED IMAGE")
        print("This file has no provenance record on the blockchain.")
        print("It might be a deepfake, a modification, or simply unregistered.")

# --- RUN THE TEST ---
# 1. Test the REAL image (The one you just registered)
verify_file("test_deepfake_prevention.jpg")

# 2. Test a FAKE image (Let's create a new random file)
fake_filename = "fake_image.jpg"
with open(fake_filename, "wb") as f:
    f.write(os.urandom(1024)) # Just random data
verify_file(fake_filename)