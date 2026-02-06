import hashlib
import json
from web3 import Web3
import os

# --- CONFIGURATION ---
# 1. PASTE YOUR PRIVATE KEY HERE (Keep this safe!)
PRIVATE_KEY = "1bbc6dd5af1acd55e9019cdab1cba2279281c1071827c9cea19e72597342c553"

# 2. This is the contract address you just deployed
CONTRACT_ADDRESS = "0xCd6f4B53d71E154dAC70a80424c5E0e1777cfD3D"

# 3. Connect to Sepolia Network (Public RPC)
rpc_url = "https://ethereum-sepolia.publicnode.com"
web3 = Web3(Web3.HTTPProvider(rpc_url))

# Check connection
if not web3.is_connected():
    print("❌ Failed to connect to Blockchain. Check your internet.")
    exit()
else:
    print("✅ Connected to Sepolia Network!")

# --- SMART CONTRACT SETUP ---
# This tells Python how to talk to your specific contract functions
contract_abi = [
    {
        "inputs": [
            {"internalType": "bytes32", "name": "_imageHash", "type": "bytes32"},
            {"internalType": "string", "name": "_modelName", "type": "string"},
            {"internalType": "string", "name": "_metadataURI", "type": "string"}
        ],
        "name": "registerImage",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    }
]

contract = web3.eth.contract(address=CONTRACT_ADDRESS, abi=contract_abi)
my_address = web3.eth.account.from_key(PRIVATE_KEY).address

# --- HELPER FUNCTION: CREATE A FAKE IMAGE ---
# We create a dummy image file just to test the registration
image_filename = "test_deepfake_prevention.jpg"
if not os.path.exists(image_filename):
    with open(image_filename, "wb") as f:
        f.write(os.urandom(1024)) # Create a random file
    print(f"📸 Created a test image file: {image_filename}")

# --- STEP 1: HASH THE IMAGE ---
# This creates the unique "Fingerprint" of the file
print("🔍 Generating digital fingerprint (SHA-256)...")
with open(image_filename, "rb") as f:
    bytes_data = f.read()
    image_hash = hashlib.sha256(bytes_data).hexdigest()
    image_hash_bytes = bytes.fromhex(image_hash) # Convert to blockchain format

print(f"🔹 Image Fingerprint: 0x{image_hash}")

# --- STEP 2: SEND TO BLOCKCHAIN ---
print("🚀 Sending transaction to Blockchain...")

# Build the transaction
tx = contract.functions.registerImage(
    image_hash_bytes,           # The fingerprint
    "StableDiffusion-XL-Test",  # The AI Model Name
    "ipfs://my-image-metadata"  # Metadata link (optional)
).build_transaction({
    'chainId': 11155111,        # Sepolia Chain ID
    'gas': 200000,
    'gasPrice': web3.eth.gas_price,
    'nonce': web3.eth.get_transaction_count(my_address),
})

# Sign the transaction with your private key
signed_tx = web3.eth.account.sign_transaction(tx, PRIVATE_KEY)

# Send it!
tx_hash = web3.eth.send_raw_transaction(signed_tx.raw_transaction)

print("✅ Transaction Sent!")
print(f"🔗 View on Explorer: https://sepolia.etherscan.io/tx/{web3.to_hex(tx_hash)}")
print("⏳ Waiting for confirmation...")

# Wait for receipt
tx_receipt = web3.eth.wait_for_transaction_receipt(tx_hash)
print("🎉 IMAGE SUCCESSFULLY REGISTERED ON THE BLOCKCHAIN!")