from neutron.common.ipv6_utils import valid_ipv6_url


def test_endpoints():
    assert valid_ipv6_url("2001:db8::17", 8080) == "[2001:db8::17]:8080"
    assert valid_ipv6_url("::", 80) == "[::]:80"
    assert valid_ipv6_url("example.org", 8443) == "example.org:8443"
    assert valid_ipv6_url("192.0.2.1", 80) == "192.0.2.1:80"
