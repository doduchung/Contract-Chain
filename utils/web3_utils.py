import json, os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

w3 = Web3(Web3.HTTPProvider(os.getenv('WEB3_PROVIDER')))

with open('contracts/ContractStorage.json') as f:
    abi = json.load(f)

contract = w3.eth.contract(
    address = Web3.to_checksum_address(os.getenv('CONTRACT_ADDRESS')),
    abi     = abi
)

def get_contract_info(chain_id: int):
    """Lấy thông tin hợp đồng từ blockchain."""
    try:
        return contract.functions.getContract(chain_id).call()
    except Exception as e:
        return None

def verify_on_chain(chain_id: int, file_hash: str):
    """Kiểm tra hash on-chain."""
    try:
        is_valid, status = contract.functions.verifyContract(
            chain_id, file_hash
        ).call()
        return is_valid, status
    except Exception as e:
        return False, -1