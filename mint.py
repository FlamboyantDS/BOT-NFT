
import json
import os
import requests
import sys
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

# --- Konfigurasi ---
# Alamat kontrak (dari file JS)
CONTRACT_ADDRESS = "0x699727F9E01A822EFdcf7333046f0461e5914b4E"
# URL RPC Base mainnet
BASE_RPC_URL = "https://mainnet.base.org"
# Titik akhir API untuk pembuatan tanda tangan
API_URL = "https://www.harmonybot.xyz/api/warplet/generateSignature/"
# ID Rantai untuk Base mainnet
CHAIN_ID = 8453

# --- Muat ABI ---
try:
    with open('abi.json', 'r') as f:
        CONTRACT_ABI = json.load(f)
except FileNotFoundError:
    print("Error: abi.json tidak ditemukan. Pastikan file tersebut berada di direktori yang sama.")
    sys.exit(1)

# --- Fungsi utama untuk minting ---
def mint_warplet(private_key, fid):
    # 1. Pengaturan koneksi Web3
    w3 = Web3(Web3.HTTPProvider(BASE_RPC_URL))
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)

    if not w3.is_connected():
        print("Error: Tidak dapat terhubung ke jaringan Base.")
        return

    # 2. Dapatkan akun dari kunci privat
    try:
        account = w3.eth.account.from_key(private_key)
        wallet_address = account.address
        print(f"Menggunakan alamat dompet: {wallet_address}")
    except Exception as e:
        print(f"Error: Kunci privat tidak valid - {e}")
        return

    # 3. Dapatkan tanda tangan dari API
    print(f"Meminta tanda tangan untuk FID {fid} dan dompet {wallet_address}...")
    try:
        response = requests.post(
            f"{API_URL}{fid}",
            headers={"Content-Type": "application/json"},
            json={"walletAddress": wallet_address}
        )
        response.raise_for_status() # Lontarkan pengecualian untuk kode status yang buruk
        data = response.json()
        signature = data['signature']
        ipfs_url = data['ipfsUrl']
        print("Berhasil menerima tanda tangan dan URL IPFS.")
    except requests.exceptions.RequestException as e:
        print(f"Error saat mendapatkan tanda tangan: {e}")
        print(f"Isi respons: {e.response.text if e.response else 'Tidak ada respons'}")
        return

    # 4. Berinteraksi dengan smart contract
    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)

    # 5. Bangun transaksi
    try:
        print("Membangun transaksi...")
        # Nilai yang akan dikirim (0.00037 ETH dalam wei)
        value_in_wei = w3.to_wei(0.00037, 'ether')

        nonce = w3.eth.get_transaction_count(wallet_address)

        tx = contract.functions.mint(
            int(fid),
            ipfs_url,
            bytes.fromhex(signature[2:]) # Ubah string heksa menjadi byte
        ).build_transaction({
            'chainId': CHAIN_ID,
            'gas': 200000, # Batas gas yang diperkirakan, dapat disesuaikan
            'gasPrice': w3.eth.gas_price,
            'nonce': nonce,
            'value': value_in_wei
        })

        # 6. Tanda tangani transaksi
        print("Menandatangani transaksi...")
        signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)

        # 7. Kirim transaksi
        print("Mengirim transaksi...")
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        print(f"Transaksi terkirim! Hash: {tx_hash.hex()}")

        # 8. Tunggu tanda terima
        print("Menunggu tanda terima transaksi...")
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=300)

        if receipt.status == 1:
            print("Mint berhasil!")
            print(f"Lihat di Basescan: https://basescan.org/tx/{tx_hash.hex()}")
        else:
            print("Mint gagal! Transaksi dikembalikan.")
            print(f"Tanda terima: {receipt}")

    except Exception as e:
        print(f"Terjadi kesalahan selama proses transaksi: {e}")


# --- Titik masuk skrip ---
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Penggunaan: python mint.py <KUNCI_PRIVAT> <FID>")
        sys.exit(1)

    private_key_input = sys.argv[1]
    fid_input = sys.argv[2]

    if not private_key_input.startswith("0x"):
        private_key_input = "0x" + private_key_input

    mint_warplet(private_key_input, fid_input)
