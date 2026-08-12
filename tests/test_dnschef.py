import unittest
from types import SimpleNamespace

from dnslib import DNSHeader, DNSQuestion, DNSRecord, RDMAP

import dnschef


class TestHandler(dnschef.DNSHandler):
    pass


def make_handler(records, strict=True):
    handler = TestHandler()
    handler.server = SimpleNamespace(
        nametodns=records,
        strict_fakedomains=strict,
        nameservers=["8.8.8.8"],
    )
    handler.client_address = ("127.0.0.1", 53000)
    return handler


class DNSChefTests(unittest.TestCase):
    def test_nameserver_protocol_parsing(self):
        self.assertEqual(
            dnschef.parse_nameserver_entry("192.0.2.53#5353#tcp"),
            ("192.0.2.53", "5353", "tcp"),
        )
        self.assertEqual(
            dnschef.parse_nameserver_entry("2001:db8::53"),
            ("2001:db8::53", "53", "udp"),
        )

    def test_truedomains_checks_exclusion_before_global_wildcard(self):
        handler = TestHandler()
        mapping = {
            "allowed.example": False,
            "*.*.*.*.*.*.*.*.*.*": "127.0.0.1",
        }

        self.assertFalse(handler.findnametodns("allowed.example", mapping))
        self.assertEqual(handler.findnametodns("intercept.example", mapping), "127.0.0.1")

    def test_strict_target_returns_h2_https_record(self):
        records = {qtype: {} for qtype in RDMAP.keys()}
        records["A"]["target.example"] = "127.0.0.1"
        handler = make_handler(records)
        request = DNSRecord(
            DNSHeader(id=1234, rd=1),
            q=DNSQuestion("target.example", dnschef.HTTPS_QTYPE_CODE),
        ).pack()

        response = DNSRecord.parse(handler.parse(request))

        self.assertEqual(response.header.rcode, 0)
        self.assertEqual(len(response.rr), 1)
        self.assertEqual(response.rr[0].rtype, dnschef.HTTPS_QTYPE_CODE)

    def test_strict_target_blocks_unconfigured_record_type(self):
        records = {qtype: {} for qtype in RDMAP.keys()}
        records["A"]["target.example"] = "127.0.0.1"
        handler = make_handler(records)
        request = DNSRecord.question("target.example", "AAAA").pack()

        response = DNSRecord.parse(handler.parse(request))

        self.assertEqual(response.header.rcode, 0)
        self.assertEqual(len(response.rr), 0)


if __name__ == "__main__":
    unittest.main()
