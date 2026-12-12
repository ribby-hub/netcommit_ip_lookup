import csv
import ipaddress
import requests


def validasi_ip(ip_str: str) -> str:
    """
    Memvalidasi apakah string merupakan alamat IPv4 atau IPv6 yang sah.
    Mengembalikan 'IPv4', 'IPv6', atau memunculkan ValueError jika tidak valid.
    """
    ip_obj = ipaddress.ip_address(ip_str.strip())
    return "IPv4" if ip_obj.version == 4 else "IPv6"


def ambil_info_ip(ip_str: str = "") -> dict:
    """
    Mengambil detail informasi alamat IP melalui REST API ipwho.is.
    Jika ip_str kosong, API akan mendeteksi IP publik perangkat pengguna.
    """
    target = ip_str.strip()
    if target:
        versi_ip = validasi_ip(target)
        url = f"https://ipwho.is/{target}"
    else:
        versi_ip = "Auto-Detect"
        url = "https://ipwho.is/"

    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    if not data.get("success", False):
        pesan_error = data.get("message", "Gagal mengambil data IP dari API.")
        raise RuntimeError(pesan_error)

    connection = data.get("connection", {})
    timezone = data.get("timezone", {})

    return {
        "ip": data.get("ip", target),
        "versi": versi_ip if target else f"IPv{ipaddress.ip_address(data.get('ip')).version}",
        "negara": data.get("country", "-"),
        "kota": data.get("city", "-"),
        "isp": connection.get("isp", "-"),
        "asn": connection.get("asn", "-"),
        "zona_waktu": timezone.get("id", "-"),
    }


def tampilkan_hasil(hasil_list: list[dict]) -> None:
    """Menampilkan daftar informasi IP dalam format tabel CLI yang rapi."""
    print("\n" + "=" * 95)
    print(f"{'IP Address':<28} | {'Tipe':<5} | {'Negara':<14} | {'Kota':<14} | {'ISP':<22}")
    print("=" * 95)
    for item in hasil_list:
        print(
            f"{str(item['ip']):<28} | "
            f"{str(item['versi']):<5} | "
            f"{str(item['negara'])[:14]:<14} | "
            f"{str(item['kota'])[:14]:<14} | "
            f"{str(item['isp'])[:22]:<22}"
        )
    print("=" * 95 + "\n")


def ekspor_ke_csv(hasil_list: list[dict], nama_file: str = "hasil_ip.csv") -> None:
    """Menyimpan hasil pencarian IP ke dalam file CSV (Fitur Backlog Activity 4)."""
    if not hasil_list:
        print("[!] Tidak ada data untuk diekspor.")
        return

    kolom = ["ip", "versi", "negara", "kota", "isp", "asn", "zona_waktu"]
    with open(nama_file, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=kolom)
        writer.writeheader()
        writer.writerows(hasil_list)
    print(f"[OK] Hasil berhasil disimpan ke '{nama_file}'.")


def cek_massal_dari_file(path_file: str) -> list[dict]:
    """Membaca daftar IP dari file teks dan mengambil informasinya satu per satu."""
    hasil_semua = []
    with open(path_file, mode="r", encoding="utf-8") as file:
        daftar_ip = [baris.strip() for baris in file if baris.strip()]

    for ip in daftar_ip:
        try:
            info = ambil_info_ip(ip)
            hasil_semua.append(info)
        except Exception as err:
            print(f"[!] Gagal memproses IP '{ip}': {err}")
    return hasil_semua


def main():
    riwayat_pencarian = []

    while True:
        print("=== NET COMMIT - IPv4/IPv6 ADDRESS LOOKUP ===")
        print("1. Cek IP Publik Saya")
        print("2. Cari Detail Alamat IPv4 / IPv6")
        print("3. Bulk Lookup dari File (Fitur Activity 4)")
        print("4. Ekspor Riwayat ke CSV (Fitur Activity 4)")
        print("0. Keluar")
        pilihan = input("Pilih menu (0-4): ").strip()

        if pilihan == "1":
            try:
                info = ambil_info_ip()
                tampilkan_hasil([info])
                riwayat_pencarian.append(info)
            except Exception as e:
                print(f"[ERROR] Terjadi kesalahan koneksi/API: {e}\n")

        elif pilihan == "2":
            ip_input = input("Masukkan alamat IPv4 atau IPv6: ").strip()
            try:
                info = ambil_info_ip(ip_input)
                tampilkan_hasil([info])
                riwayat_pencarian.append(info)
            except ValueError:
                print("[ERROR] Format alamat IPv4/IPv6 tidak valid!\n")
            except Exception as e:
                print(f"[ERROR] Gagal mengambil data: {e}\n")

        elif pilihan == "3":
            nama_file = input("Masukkan nama file (default: sample_ips.txt): ").strip() or "sample_ips.txt"
            try:
                hasil_bulk = cek_massal_dari_file(nama_file)
                if hasil_bulk:
                    tampilkan_hasil(hasil_bulk)
                    riwayat_pencarian.extend(hasil_bulk)
            except FileNotFoundError:
                print(f"[ERROR] File '{nama_file}' tidak ditemukan.\n")

        elif pilihan == "4":
            ekspor_ke_csv(riwayat_pencarian)

        elif pilihan == "0":
            print("Terima kasih telah menggunakan aplikasi Net Commit.")
            break
        else:
            print("[!] Pilihan tidak tersedia.\n")


if __name__ == "__main__":
    main()