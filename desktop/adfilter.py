"""Local domain-based subresource filter; no network or logging."""
DOMAINS = frozenset(["doubleclick.net","googlesyndication.com","googleadservices.com","adservice.google.com","adnxs.com","adsrvr.org","criteo.com","criteo.net","taboola.com","outbrain.com","rubiconproject.com","pubmatic.com","openx.net","scorecardresearch.com","quantserve.com","google-analytics.com","analytics.google.com","googletagmanager.com","demdex.net","mathtag.com","advertising.com","bidswitch.net","casalemedia.com","smartadserver.com","adform.net"])
def is_blocked(host):
    host = (host or '').lower().rstrip('.')
    return any(host == d or host.endswith('.' + d) for d in DOMAINS)
