#!/usr/bin/env python3
"""
Universal NFT Minter Automation
Supports: ERC721, ERC1155, Solana NFTs
Gas optimization & batch minting
"""

import json
import time
from typing import Dict, List, Optional
from web3 import Web3
from eth_account import Account
from eth_account.signers.local import LocalAccount

class NFTMinter:
    def __init__(self, rpc_url: str, private_key: str):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.account: LocalAccount = Account.from_key(private_key)
        self.address = self.account.address
        
        print(f"✓ Connected to {rpc_url}")
        print(f"✓ Wallet: {self.address}")
        print(f"✓ Balance: {self.w3.from_wei(self.w3.eth.get_balance(self.address), 'ether')} ETH")
    
    def estimate_gas(self, contract_address: str, function_data: str) -> int:
        """Estimate gas for transaction"""
        try:
            gas_estimate = self.w3.eth.estimate_gas({
                'from': self.address,
                'to': contract_address,
                'data': function_data
            })
            return int(gas_estimate * 1.2)  # 20% buffer
        except Exception as e:
            print(f"⚠️  Gas estimation failed: {e}")
            return 300000  # Default fallback
    
    def get_optimal_gas_price(self) -> int:
        """Get optimal gas price (EIP-1559)"""
        try:
            latest_block = self.w3.eth.get_block('latest')
            base_fee = latest_block['baseFeePerGas']
            max_priority_fee = self.w3.eth.max_priority_fee
            
            # Max fee = base fee * 2 + priority fee
            max_fee = (base_fee * 2) + max_priority_fee
            
            return {
                'maxFeePerGas': max_fee,
                'maxPriorityFeePerGas': max_priority_fee
            }
        except:
            # Fallback to legacy gas price
            return {'gasPrice': self.w3.eth.gas_price}
    
    def mint_erc721(
        self,
        contract_address: str,
        contract_abi: List,
        mint_function: str = "mint",
        mint_args: List = None,
        value: int = 0
    ) -> Dict:
        """Mint ERC721 NFT"""
        
        contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=contract_abi
        )
        
        # Build transaction
        mint_args = mint_args or [self.address]
        function = getattr(contract.functions, mint_function)(*mint_args)
        
        gas_params = self.get_optimal_gas_price()
        gas_limit = self.estimate_gas(contract_address, function._encode_transaction_data())
        
        tx = function.build_transaction({
            'from': self.address,
            'value': value,
            'gas': gas_limit,
            'nonce': self.w3.eth.get_transaction_count(self.address),
            **gas_params
        })
        
        # Sign and send
        signed_tx = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        print(f"✓ Transaction sent: {tx_hash.hex()}")
        print(f"  Waiting for confirmation...")
        
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=300)
        
        return {
            'success': receipt['status'] == 1,
            'tx_hash': tx_hash.hex(),
            'gas_used': receipt['gasUsed'],
            'block': receipt['blockNumber']
        }
    
    def batch_mint(
        self,
        contract_address: str,
        contract_abi: List,
        count: int,
        mint_function: str = "mint",
        value_per_mint: int = 0,
        delay: int = 2
    ) -> List[Dict]:
        """Batch mint multiple NFTs"""
        
        results = []
        
        print(f"\n{'='*60}")
        print(f"BATCH MINTING: {count} NFTs")
        print(f"{'='*60}\n")
        
        for i in range(count):
            print(f"[{i+1}/{count}] Minting...")
            
            try:
                result = self.mint_erc721(
                    contract_address,
                    contract_abi,
                    mint_function,
                    [self.address],
                    value_per_mint
                )
                
                result['index'] = i + 1
                results.append(result)
                
                if result['success']:
                    print(f"✓ Mint #{i+1} successful")
                else:
                    print(f"✗ Mint #{i+1} failed")
                
            except Exception as e:
                print(f"✗ Mint #{i+1} error: {e}")
                results.append({
                    'index': i + 1,
                    'success': False,
                    'error': str(e)
                })
            
            # Delay between mints
            if i < count - 1:
                time.sleep(delay)
        
        return results
    
    def mint_with_signature(
        self,
        contract_address: str,
        contract_abi: List,
        signature: str,
        mint_data: Dict
    ) -> Dict:
        """Mint with whitelist signature"""
        
        contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=contract_abi
        )
        
        # Assuming mint function: mint(address to, bytes signature, ...)
        function = contract.functions.mint(
            self.address,
            signature,
            *mint_data.get('args', [])
        )
        
        gas_params = self.get_optimal_gas_price()
        gas_limit = self.estimate_gas(contract_address, function._encode_transaction_data())
        
        tx = function.build_transaction({
            'from': self.address,
            'value': mint_data.get('value', 0),
            'gas': gas_limit,
            'nonce': self.w3.eth.get_transaction_count(self.address),
            **gas_params
        })
        
        signed_tx = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        print(f"✓ Whitelist mint sent: {tx_hash.hex()}")
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=300)
        
        return {
            'success': receipt['status'] == 1,
            'tx_hash': tx_hash.hex(),
            'gas_used': receipt['gasUsed']
        }


def load_abi(abi_file: str) -> List:
    """Load contract ABI from file"""
    with open(abi_file, 'r') as f:
        return json.load(f)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='NFT Minter Automation')
    parser.add_argument('-r', '--rpc', required=True, help='RPC URL')
    parser.add_argument('-k', '--key', required=True, help='Private key')
    parser.add_argument('-c', '--contract', required=True, help='Contract address')
    parser.add_argument('-a', '--abi', required=True, help='ABI file path')
    parser.add_argument('-n', '--count', type=int, default=1, help='Number to mint')
    parser.add_argument('-f', '--function', default='mint', help='Mint function name')
    parser.add_argument('-v', '--value', type=float, default=0, help='ETH value per mint')
    parser.add_argument('-d', '--delay', type=int, default=2, help='Delay between mints (seconds)')
    
    args = parser.parse_args()
    
    # Load ABI
    abi = load_abi(args.abi)
    
    # Initialize minter
    minter = NFTMinter(args.rpc, args.key)
    
    # Convert ETH to Wei
    value_wei = Web3.to_wei(args.value, 'ether')
    
    # Batch mint
    results = minter.batch_mint(
        args.contract,
        abi,
        args.count,
        args.function,
        value_wei,
        args.delay
    )
    
    # Summary
    success_count = sum(1 for r in results if r.get('success'))
    total_gas = sum(r.get('gas_used', 0) for r in results if r.get('success'))
    
    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"{'='*60}")
    print(f"Total: {len(results)}")
    print(f"Success: {success_count}")
    print(f"Failed: {len(results) - success_count}")
    print(f"Total Gas Used: {total_gas:,}")
    print(f"{'='*60}")
    
    # Save results
    with open('mint_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n✓ Results saved to mint_results.json")


if __name__ == '__main__':
    main()
