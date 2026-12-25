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


class Redirected(SystemExit):
    """A redirect that was not followed. `path` is where it pointed on the provider's own
    address, or ""."""

    path = ""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Stops at a redirect, since a key must never follow one to another address, and says
    what was asked and where it pointed: never the query, a header or the key. `moved` is
    what to look at when it points to another address on one of the provider's own `hosts`."""

    def __init__(self, name: str, hosts: list[str], moved: str = ""):
        self.name, self.hosts, self.moved = name, hosts, moved

    def http_error_302(self, request, answer, status, message, headers):
        asked, method = urllib.parse.urlsplit(request.full_url), request.get_method()
        try:
            to = urllib.parse.urlsplit(urllib.parse.urljoin(request.full_url, headers["Location"] or "none:"))
            web = to.scheme in ("http", "https") and to.hostname
        except ValueError:
            web = None
        if web and to.hostname in self.hosts:
            look = self.moved
        else:
            look = (f"That is not {self.name}'s address: something between this machine and {self.name} answered. Look at the "
                    "agent's own connection, or the token it has stored; the church's settings are not the cause.")
        done = "." if method in ("GET", "HEAD") else f", and this may not have been done: look at {self.name} before it is tried again."
        stop = Redirected(f"{method} {asked.hostname}{asked.path} was answered with a redirect ({status}) to "
                         f"{to.hostname + to.path if web else 'something that is not a web address'}. It was not followed, so the key went no "
                         f"further{done} {look}".strip())
        stop.path = to.path if web and to.hostname in self.hosts else ""
        raise stop

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302
