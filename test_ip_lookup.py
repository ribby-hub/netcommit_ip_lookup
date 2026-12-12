import unittest
from unittest.mock import patch, MagicMock
import requests
from ip_lookup import validasi_ip, ambil_info_ip


class TestIPLookup(unittest.TestCase):

    def test_tc01_validasi_ipv4_valid(self):
        """TC-01: Memastikan alamat IPv4 valid terdeteksi dengan benar."""
        self.assertEqual(validasi_ip("8.8.8.8"), "IPv4")

    def test_tc02_validasi_ipv6_valid(self):
        """TC-02: Memastikan alamat IPv6 valid terdeteksi dengan benar."""
        self.assertEqual(validasi_ip("2001:4860:4860::8888"), "IPv6")

    def test_tc03_validasi_ip_tidak_valid(self):
        """TC-03: Memastikan format IP salah memunculkan ValueError."""
        with self.assertRaises(ValueError):
            validasi_ip("999.999.1.1")
        with self.assertRaises(ValueError):
            validasi_ip("bukan-alamat-ip")

    @patch("ip_lookup.requests.get")
    def test_tc04_ambil_info_ip_sukses_dan_gagal(self, mock_get):
        """TC-04: Menguji respons API sukses dan penanganan error koneksi."""
        # Simulasi respons API sukses
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "success": True,
            "ip": "8.8.8.8",
            "country": "United States",
            "city": "Mountain View",
            "connection": {"isp": "Google LLC", "asn": 15169},
            "timezone": {"id": "America/Los_Angeles"},
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        hasil = ambil_info_ip("8.8.8.8")
        self.assertEqual(hasil["negara"], "United States")
        self.assertEqual(hasil["isp"], "Google LLC")

        # Simulasi koneksi API bermasalah (Timeout)
        mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")
        with self.assertRaises(requests.exceptions.Timeout):
            ambil_info_ip("8.8.8.8")


if __name__ == "__main__":
    unittest.main()