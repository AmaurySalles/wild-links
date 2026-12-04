"""Collectible cards as Apple Wallet passes and Google Wallet save links, in web/wallet/."""

import base64
import hashlib
import io
import json
import logging
import os
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import pkcs7

from pipeline.config import ROOT

log = logging.getLogger(__name__)

WEB_DIR = ROOT / "web"
# Swap for WEB_DIR / "data" / "trail-stops-v2.geojson" once issue #17 lands (see web/js/trail.js).
DATA_FILE = WEB_DIR / "fixtures" / "trail-stops-v2.geojson"
OUT_DIR = WEB_DIR / "wallet"
ICONS = ("icon.png", "icon@2x.png")
ORGANISATION = "NaturTrail Lëtzebuerg"
GOOGLE_CLASS_SUFFIX = "wildlinks-collectible"
GOOGLE_SAVE_URL = "https://pay.google.com/gp/v/save/"


@dataclass(frozen=True)
class Card:
    habitat_id: int
    station: str
    biome: str
    name_en: str
    name_fr: str
    name_lb: str
    scientific_name: str
    kid_fact: str

    @property
    def barcode(self) -> str:
        return f"wildlinks:card:{self.habitat_id}"


@dataclass(frozen=True)
class AppleCredentials:
    pass_type_id: str
    team_id: str
    cert: Path
    key: Path
    wwdr: Path

    @classmethod
    def from_env(cls) -> "AppleCredentials | None":
        names = ("PASS_TYPE_ID", "TEAM_ID", "CERT", "KEY", "WWDR")
        values = [os.environ.get(f"WALLET_APPLE_{name}") for name in names]
        if not all(values):
            return None
        pass_type_id, team_id, cert, key, wwdr = (str(v) for v in values)
        return cls(pass_type_id, team_id, Path(cert), Path(key), Path(wwdr))


@dataclass(frozen=True)
class GoogleCredentials:
    issuer_id: str
    service_account_key: Path

    @classmethod
    def from_env(cls) -> "GoogleCredentials | None":
        issuer_id = os.environ.get("WALLET_GOOGLE_ISSUER_ID")
        key = os.environ.get("WALLET_GOOGLE_SA_KEY")
        if not (issuer_id and key):
            return None
        return cls(issuer_id, Path(key))


def load_cards(path: Path = DATA_FILE) -> list[Card]:
    features = json.loads(path.read_text())["features"]
    cards = []
    for feature in features:
        props = feature["properties"]
        if "collectible_card" not in props:
            continue
        card = props["collectible_card"]
        cards.append(
            Card(
                habitat_id=props["habitat_id"],
                station=props["name"],
                biome=props["biome"],
                name_en=card["names"]["en"],
                name_fr=card["names"]["fr"],
                name_lb=card["names"]["lb"],
                scientific_name=card["scientific_name"],
                kid_fact=card["kid_fact"],
            )
        )
    return sorted(cards, key=lambda c: c.habitat_id)


def apple_pass(card: Card, total: int, creds: AppleCredentials | None) -> dict:
    return {
        "formatVersion": 1,
        "passTypeIdentifier": creds.pass_type_id if creds else "pass.TBD",
        "teamIdentifier": creds.team_id if creds else "TBD",
        "serialNumber": f"wildlinks-card-{card.habitat_id}",
        "organizationName": ORGANISATION,
        "description": f"Collectible card {card.habitat_id}: {card.name_en}",
        "backgroundColor": "rgb(214, 235, 239)",
        "foregroundColor": "rgb(18, 74, 94)",
        "labelColor": "rgb(85, 112, 121)",
        "generic": {
            "primaryFields": [
                {"key": "animal", "label": "Animal", "value": card.name_en}
            ],
            "secondaryFields": [
                {"key": "station", "label": "Station", "value": card.station}
            ],
            "auxiliaryFields": [
                {
                    "key": "card",
                    "label": "Card",
                    "value": f"{card.habitat_id} of {total}",
                },
                {"key": "biome", "label": "Habitat", "value": card.biome},
            ],
            "backFields": [
                {"key": "fact", "label": "Fun fact", "value": card.kid_fact},
                {
                    "key": "names",
                    "label": "Names",
                    "value": f"LB: {card.name_lb}\nFR: {card.name_fr}\n"
                    f"EN: {card.name_en}\n{card.scientific_name}",
                },
            ],
        },
        "barcodes": [
            {
                "format": "PKBarcodeFormatQR",
                "message": card.barcode,
                "messageEncoding": "iso-8859-1",
            }
        ],
    }


def sign_pkpass(folder: Path, creds: AppleCredentials) -> bytes:
    files = {p.name: p.read_bytes() for p in sorted(folder.iterdir())}
    manifest = json.dumps(
        {name: hashlib.sha1(data).hexdigest() for name, data in files.items()}
    ).encode()
    cert = x509.load_pem_x509_certificate(creds.cert.read_bytes())
    key = serialization.load_pem_private_key(creds.key.read_bytes(), password=None)
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValueError(f"{creds.key} is not an RSA private key")
    wwdr = x509.load_pem_x509_certificate(creds.wwdr.read_bytes())
    signature = (
        pkcs7.PKCS7SignatureBuilder()
        .set_data(manifest)
        .add_signer(cert, key, hashes.SHA256())
        .add_certificate(wwdr)
        .sign(
            serialization.Encoding.DER,
            [pkcs7.PKCS7Options.DetachedSignature, pkcs7.PKCS7Options.Binary],
        )
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
        archive.writestr("manifest.json", manifest)
        archive.writestr("signature", signature)
    return buffer.getvalue()


def write_apple(card: Card, total: int, creds: AppleCredentials | None) -> str | None:
    folder = OUT_DIR / "apple" / f"card-{card.habitat_id}.pass"
    folder.mkdir(parents=True, exist_ok=True)
    pass_json = apple_pass(card, total, creds)
    (folder / "pass.json").write_text(
        json.dumps(pass_json, ensure_ascii=False, indent=1)
    )
    for icon in ICONS:
        shutil.copy(OUT_DIR / "assets" / icon, folder / icon)
    if creds is None:
        return None
    pkpass = OUT_DIR / "apple" / f"card-{card.habitat_id}.pkpass"
    pkpass.write_bytes(sign_pkpass(folder, creds))
    return pkpass.relative_to(WEB_DIR).as_posix()


def localized(text: str) -> dict:
    return {"defaultValue": {"language": "en", "value": text}}


def google_object(card: Card, total: int, issuer_id: str) -> dict:
    return {
        "id": f"{issuer_id}.wildlinks-card-{card.habitat_id}",
        "classId": f"{issuer_id}.{GOOGLE_CLASS_SUFFIX}",
        "state": "ACTIVE",
        "hexBackgroundColor": "#d6ebef",
        "cardTitle": localized(ORGANISATION),
        "header": localized(card.name_en),
        "subheader": localized(f"Card {card.habitat_id} of {total}"),
        "textModulesData": [
            {"id": "station", "header": "Station", "body": card.station},
            {"id": "fact", "header": "Fun fact", "body": card.kid_fact},
        ],
        "barcode": {"type": "QR_CODE", "value": card.barcode},
    }


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def google_save_link(obj: dict, creds: GoogleCredentials) -> str:
    account = json.loads(creds.service_account_key.read_text())
    header = {"alg": "RS256", "typ": "JWT", "kid": account["private_key_id"]}
    claims = {
        "iss": account["client_email"],
        "aud": "google",
        "typ": "savetowallet",
        "payload": {
            "genericClasses": [{"id": obj["classId"]}],
            "genericObjects": [obj],
        },
    }
    signing_input = (
        f"{b64url(json.dumps(header).encode())}.{b64url(json.dumps(claims).encode())}"
    )
    key = serialization.load_pem_private_key(
        account["private_key"].encode(), password=None
    )
    if not isinstance(key, rsa.RSAPrivateKey):
        raise ValueError(f"{creds.service_account_key} has no RSA private key")
    signature = key.sign(signing_input.encode(), padding.PKCS1v15(), hashes.SHA256())
    return f"{GOOGLE_SAVE_URL}{signing_input}.{b64url(signature)}"


def write_google(card: Card, total: int, creds: GoogleCredentials | None) -> str | None:
    folder = OUT_DIR / "google"
    folder.mkdir(parents=True, exist_ok=True)
    obj = google_object(card, total, creds.issuer_id if creds else "ISSUER_ID")
    (folder / f"card-{card.habitat_id}.json").write_text(
        json.dumps(obj, ensure_ascii=False, indent=1)
    )
    return google_save_link(obj, creds) if creds else None


def build() -> None:
    cards = load_cards()
    apple = AppleCredentials.from_env()
    google = GoogleCredentials.from_env()
    if apple is None:
        log.warning("no WALLET_APPLE_* credentials: writing unsigned pass templates")
    if google is None:
        log.warning("no WALLET_GOOGLE_* credentials: writing objects without links")
    manifest = {
        str(card.habitat_id): {
            "apple": write_apple(card, len(cards), apple),
            "google": write_google(card, len(cards), google),
        }
        for card in cards
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    log.info("%d cards -> %s", len(cards), OUT_DIR)
