# Skrip Auto-Minting Warplet

Skrip ini mengotomatiskan proses minting NFT Warplet dari [harmonybot.xyz](https://www.harmonybot.xyz).

## Persyaratan

- Python 3.6+
- Pustaka Python: `requests` dan `web3`

## Instalasi

1.  **Instal pustaka yang diperlukan:**

    ```bash
    pip install requests web3
    ```

2.  **Dapatkan file yang diperlukan:**
    Pastikan Anda memiliki file `mint.py` dan `abi.json` di direktori yang sama.

## Cara Menggunakan

Jalankan skrip dari terminal Anda menggunakan perintah berikut:

```bash
python mint.py <KUNCI_PRIVAT> <FID>
```

### Argumen

-   `<KUNCI_PRIVAT>`: Kunci privat dompet Ethereum Anda. Ini diperlukan untuk menandatangani transaksi minting. Anda dapat menyediakannya dengan atau tanpa awalan `0x`.
-   `<FID>`: ID Farcaster Anda. Ini adalah ID yang terkait dengan Warplet yang ingin Anda minting.

### Contoh

```bash
python mint.py 0xabc123... 18069
```

## ⚠️ Peringatan Keamanan

**JANGAN PERNAH MEMBAGIKAN KUNCI PRIVAT ANDA DENGAN SIAPA PUN.**

Skrip ini dirancang untuk berjalan secara lokal di mesin Anda. Kunci privat Anda hanya digunakan untuk menandatangani transaksi secara lokal dan tidak dikirim ke server eksternal mana pun. Namun, selalu berhati-hati saat menangani kunci privat. Pertimbangkan untuk menggunakan dompet sekali pakai yang didanai hanya dengan jumlah yang diperlukan untuk minting.
