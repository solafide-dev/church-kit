"""How the kit opens a connection by itself: whose certificates it believes, and what it
says when an answer is a redirect a key must not follow."""

from __future__ import annotations

import ssl
import urllib.parse
import urllib.request


def trust() -> ssl.SSLContext:
    """The certificates this machine trusts (with SSL_CERT_FILE and SSL_CERT_DIR, where they
    are set), and with them the list in `certifi`, where that is installed. The machine's own
    may hold one its connection needs that no public list has; and Windows hands Python only
    the part of its list it has used before."""
    context = ssl.create_default_context()
    try:
        import certifi
    except ImportError:
        return context
    context.load_verify_locations(cafile=certifi.where())
    return context


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Stops at a redirect, since a key must never follow one to another address, and says
    what was asked and where it pointed: never the query, a header or the key. `moved` is
    what to look at when it points to another address on one of the provider's own `hosts`."""

    def __init__(self, name: str, hosts: list[str], moved: str = ""):
        self.name, self.hosts, self.moved = name, hosts, moved

    def redirect_request(self, request, answer, status, message, headers, address):
        asked, to = urllib.parse.urlsplit(request.full_url), urllib.parse.urlsplit(address)
        if to.hostname in self.hosts:
            look = self.moved
        else:
            look = (f"That is not {self.name}'s address: something between this machine and {self.name} answered. Look at the "
                    "agent's own connection, or the token it has stored; the church's settings are not the cause.")
        raise SystemExit(f"{request.get_method()} {asked.hostname}{asked.path} was answered with a redirect ({status}) to "
                         f"{to.hostname}{to.path}. It was not followed, so the key went no further and this was not done. {look}".strip())
