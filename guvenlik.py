"""Şifreleri düz metin yerine tuzlu PBKDF2 özeti olarak saklar."""
import hashlib
import hmac
import secrets

_ONEK = "pbkdf2$"
_TEKRAR = 600_000


def ozet_mi(kayitli):
    return str(kayitli).startswith(_ONEK)


def hashle(sifre):
    tuz = secrets.token_hex(16)
    ozet = hashlib.pbkdf2_hmac("sha256", sifre.encode(), bytes.fromhex(tuz), _TEKRAR).hex()
    return f"{_ONEK}{tuz}${ozet}"


def dogrula(sifre, kayitli):
    if not sifre or not kayitli:
        return False
    if not ozet_mi(kayitli):  # eski düz metin kayıt
        return hmac.compare_digest(sifre.encode(), str(kayitli).encode())
    _, tuz, ozet = str(kayitli).split("$")
    yeni = hashlib.pbkdf2_hmac("sha256", sifre.encode(), bytes.fromhex(tuz), _TEKRAR).hex()
    return hmac.compare_digest(yeni, ozet)
