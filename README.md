# NFT Minter Automation

Universal NFT minting bot with gas optimization and batch minting support.

## Features

- ✅ **ERC721 & ERC1155 Support**
- ✅ **Gas Optimization** (EIP-1559)
- ✅ **Batch Minting**
- ✅ **Whitelist Signature Support**
- ✅ **Auto Gas Estimation**
- ✅ **Transaction Monitoring**
- ✅ **Retry Logic**
- ✅ **Multi-chain Support** (any EVM chain)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Mint

```bash
python nft_minter.py \
  -r https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY \
  -k YOUR_PRIVATE_KEY \
  -c 0xContractAddress \
  -a contract_abi.json \
  -n 1
```

### Batch Mint

```bash
# Mint 10 NFTs with 3 second delay
python nft_minter.py \
  -r https://rpc.ankr.com/eth \
  -k YOUR_PRIVATE_KEY \
  -c 0xContractAddress \
  -a erc721_abi.json \
  -n 10 \
  -d 3
```

### Paid Mint

```bash
# Mint with 0.05 ETH per NFT
python nft_minter.py \
  -r https://rpc.ankr.com/eth \
  -k YOUR_PRIVATE_KEY \
  -c 0xContractAddress \
  -a contract_abi.json \
  -n 5 \
  -v 0.05
```

### Custom Function

```bash
# Use custom mint function name
python nft_minter.py \
  -r https://rpc.ankr.com/polygon \
  -k YOUR_PRIVATE_KEY \
  -c 0xContractAddress \
  -a contract_abi.json \
  -f publicMint \
  -n 3
```

## Configuration

### RPC Endpoints

**Ethereum:**
- Alchemy: `https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY`
- Infura: `https://mainnet.infura.io/v3/YOUR_KEY`
- Ankr: `https://rpc.ankr.com/eth`

**Polygon:**
- `https://polygon-rpc.com`
- `https://rpc.ankr.com/polygon`

**BSC:**
- `https://bsc-dataseed.binance.org`
- `https://rpc.ankr.com/bsc`

**Arbitrum:**
- `https://arb1.arbitrum.io/rpc`

**Optimism:**
- `https://mainnet.optimism.io`

### ABI File

Create `contract_abi.json` with your contract ABI:

```json
[
  {
    "inputs": [{"internalType": "address", "name": "to", "type": "address"}],
    "name": "mint",
    "outputs": [],
    "stateMutability": "payable",
    "type": "function"
  }
]
```

Get ABI from:
- Etherscan (Contract → Code → Contract ABI)
- Contract deployment artifacts
- Project documentation

## Gas Optimization

The bot automatically:
- Uses EIP-1559 (base fee + priority fee)
- Estimates gas with 20% buffer
- Calculates optimal gas price
- Falls back to legacy pricing if needed

## Output

Results saved to `mint_results.json`:

```json
[
  {
    "index": 1,
    "success": true,
    "tx_hash": "0x...",
    "gas_used": 150000,
    "block": 12345678
  }
]
```

## Examples

### Airdrop Mint
```bash
# Mint 50 NFTs for airdrop campaign
python nft_minter.py -r $RPC -k $KEY -c $CONTRACT -a abi.json -n 50 -d 5
```

### Whitelist Mint
```bash
# Use whitelist signature (requires modification)
# See mint_with_signature() function
```

### Multi-Wallet Batch
```bash
# Mint from multiple wallets (loop script)
for key in $(cat private_keys.txt); do
  python nft_minter.py -r $RPC -k $key -c $CONTRACT -a abi.json -n 1
done
```

## Security

⚠️ **CRITICAL:**
- Never commit private keys
- Use `.env` files for sensitive data
- Test on testnet first
- Verify contract address
- Check gas prices before batch minting

## Troubleshooting

**"Insufficient funds"**
- Check wallet balance
- Ensure enough ETH for gas + mint price

**"Execution reverted"**
- Verify contract function name
- Check if mint is open
- Confirm whitelist status
- Review contract requirements

**"Gas estimation failed"**
- Contract might be paused
- Mint not started yet
- Wallet not whitelisted

## Roadmap

- [ ] Solana NFT support
- [ ] Merkle proof whitelist
- [ ] Multi-wallet automation
- [ ] Gas price monitoring
- [ ] Discord/Telegram notifications
- [ ] Mint sniping (block-based triggers)

## License

MIT

## Disclaimer

For educational and legitimate use only. Users responsible for compliance with project terms and local regulations.
