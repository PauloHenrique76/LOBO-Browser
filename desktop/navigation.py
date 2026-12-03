"""Pure address-bar policy (no network)."""
import ipaddress
from urllib.parse import urlsplit, urlencode
import re
SEARCH = 'https://duckduckgo.com/?'
def resolve_input(value: str) -> str:
    value = value.strip()
    if not value:
        return ''
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError('Caracteres de controle não permitidos.')
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', value):
        if re.match(r'^https?://', value, re.I):
            return validate_web_url(value)
        if not re.match(r'^[^\s/:]+:\d+(?:[/?#]|$)', value):
            raise ValueError('Somente endereços HTTP e HTTPS são permitidos.')
    if not any(c.isspace() for c in value):
        if value.startswith('//'):
            return validate_web_url('https:' + value)
        candidate = 'https://' + value
        try:
            p = urlsplit(candidate)
            host = p.hostname or ''
            is_ip = False
            try:
                ipaddress.ip_address(host)
                is_ip = True
            except ValueError:
                pass
            if is_ip or host.lower() == 'localhost' or ('.' in host and not host.startswith('.')):
                return validate_web_url(candidate)
        except ValueError:
            if '.' in value or value.startswith('['):
                raise
    return SEARCH + urlencode({'q': value})
def validate_web_url(url: str) -> str:
    if any(c.isspace() or ord(c) < 32 for c in url) or '\\' in url:
        raise ValueError('Endereço inválido: espaços ou barras invertidas.')
    p = urlsplit(url)
    if p.scheme.lower() not in ('http', 'https') or not p.hostname:
        raise ValueError('Endereço web inválido.')
    if p.username is not None or p.password is not None:
        raise ValueError('Endereço com credenciais embutidas não permitido.')
    _ = p.port
    return url
