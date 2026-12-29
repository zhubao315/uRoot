"""Obsidian-compatible DNA research extension store.

Layout (never modifies Vault Schema 1.0 files)::

    <vault>/dna-research/
      _meta/dna-schema.yml
      consent/ kits/ matches/ segments/ clusters/
      haplogroups/ triangulations/ claims/ hypotheses/ reports/
      encrypted/   # only ciphertext for local sensitive files (never committed)

Raw genotype files are rejected.  Encryption uses AES-256-GCM with PBKDF2-
SHA-256 via ``cryptography`` when available; missing dependency raises a clear
error instead of silently writing plaintext.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from .constants import DNA_SCHEMA_VERSION, RAW_GENOTYPE_EXTENSIONS
from .models import (
    ConsentRecord,
    DNAClaim,
    DNACluster,
    DNAMatch,
    DNAProfile,
    DNASegment,
    DNATriangulation,
    HaplogroupObservation,
    ImportReport,
)

DNA_DIR = "dna-research"
COLLECTIONS = {
    "consent": "consent_id",
    "kits": "profile_id",
    "matches": "match_id",
    "segments": "segment_id",
    "clusters": "cluster_id",
    "haplogroups": "observation_id",
    "triangulations": "triangulation_id",
    "claims": "claim_id",
    "hypotheses": "hypothesis_id",
    "reports": "import_id",
}
RECORD_TYPES = {
    "consent": ConsentRecord,
    "kits": DNAProfile,
    "matches": DNAMatch,
    "segments": DNASegment,
    "clusters": DNACluster,
    "haplogroups": HaplogroupObservation,
    "triangulations": DNATriangulation,
    "claims": DNAClaim,
    "reports": ImportReport,
}


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _yaml_dump(data: dict[str, Any]) -> str:
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, default_flow_style=False)


def _yaml_load(text: str) -> dict[str, Any]:
    loaded = yaml.safe_load(text)
    if not isinstance(loaded, dict):
        raise ValueError("DNA record YAML must be a mapping")
    return loaded


class DNAVaultStore:
    def __init__(self, vault_root: str | Path) -> None:
        self.vault_root = Path(vault_root)
        self.dna_dir = self.vault_root / DNA_DIR
        self.meta_dir = self.dna_dir / "_meta"

    # ------------------------------------------------------------------ layout
    def ensure_layout(self) -> None:
        self.meta_dir.mkdir(parents=True, exist_ok=True)
        for name in COLLECTIONS:
            (self.dna_dir / name).mkdir(parents=True, exist_ok=True)
        (self.dna_dir / "encrypted").mkdir(parents=True, exist_ok=True)
        schema_file = self.meta_dir / "dna-schema.yml"
        if not schema_file.is_file():
            schema_file.write_text(
                _yaml_dump(
                    {
                        "schema": "uroot-dna-research",
                        "schema_version": DNA_SCHEMA_VERSION,
                        "product_version": "0.0.8",
                        "extension_only": True,
                        "modifies_vault_schema_1_0": False,
                        "raw_genotype_allowed": False,
                        "note": "DNA 扩展层独立于 Vault Schema 1.0；原始基因型文件不得进入此目录或 Git。",
                    }
                ),
                encoding="utf-8",
            )

    def schema_version(self) -> str:
        schema_file = self.meta_dir / "dna-schema.yml"
        if not schema_file.is_file():
            return ""
        data = _yaml_load(schema_file.read_text(encoding="utf-8"))
        return str(data.get("schema_version", ""))

    def migrate(self) -> dict[str, Any]:
        self.ensure_layout()
        version = self.schema_version()
        if version and version != DNA_SCHEMA_VERSION:
            major, minor = version.split(".")[0], version.split(".")[1] if "." in version else "0"
            current_major, current_minor = DNA_SCHEMA_VERSION.split(".")
            if int(major) > int(current_major) or (major == current_major and int(minor) > int(current_minor)):
                raise ValueError(f"dna-research schema {version} is newer than supported {DNA_SCHEMA_VERSION}")
        # Schema 1.0 needs no destructive migration; ensure all directories exist.
        self.ensure_layout()
        return {"from": version or "unversioned", "to": DNA_SCHEMA_VERSION, "lossless": True, "actions": ["ensure_directories", "ensure_meta"]}

    # ----------------------------------------------------------------- records
    def _record_path(self, collection: str, record_id: str) -> Path:
        if collection not in COLLECTIONS:
            raise KeyError(f"unknown DNA collection: {collection}")
        safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in record_id)
        return self.dna_dir / collection / f"{safe}.yml"

    def save_record(self, collection: str, record: dict[str, Any] | Any) -> Path:
        self.ensure_layout()
        if not isinstance(record, dict):
            if hasattr(record, "to_dict"):
                record = record.to_dict()
            else:
                raise TypeError("record must be a mapping or dataclass")
        id_field = COLLECTIONS[collection]
        record_id = record.get(id_field)
        if not record_id:
            raise ValueError(f"{collection}: missing id field {id_field}")
        payload = {
            "schema_version": DNA_SCHEMA_VERSION,
            "record_type": collection,
            **record,
        }
        path = self._record_path(collection, str(record_id))
        path.write_text(_yaml_dump(payload), encoding="utf-8")
        return path

    def save_records(self, collection: str, records: list[Any]) -> list[Path]:
        return [self.save_record(collection, r) for r in records]

    def load_collection(self, collection: str) -> list[dict[str, Any]]:
        if collection not in COLLECTIONS:
            raise KeyError(f"unknown DNA collection: {collection}")
        directory = self.dna_dir / collection
        if not directory.is_dir():
            return []
        out: list[dict[str, Any]] = []
        for path in sorted(directory.glob("*.yml")):
            data = _yaml_load(path.read_text(encoding="utf-8"))
            data.pop("schema_version", None)
            data.pop("record_type", None)
            out.append(data)
        return out

    def load_typed(self, collection: str) -> list[Any]:
        cls = RECORD_TYPES.get(collection)
        rows = self.load_collection(collection)
        if cls is None:
            return rows
        return [cls.from_dict(row) for row in rows]

    def validate_store(self) -> dict[str, Any]:
        errors: list[str] = []
        counts: dict[str, int] = {}
        for collection in COLLECTIONS:
            if collection not in RECORD_TYPES:
                continue
            rows = self.load_typed(collection)
            counts[collection] = len(rows)
            for row in rows:
                problems = row.validate()
                if problems:
                    errors.extend(f"{collection}: {p}" for p in problems)
        return {"ok": not errors, "counts": counts, "errors": errors}

    def export_bundle(self) -> dict[str, Any]:
        return {
            "format": "uroot-dna-research-bundle",
            "format_version": 1,
            "schema_version": DNA_SCHEMA_VERSION,
            "exported_at": _now(),
            "collections": {name: self.load_collection(name) for name in COLLECTIONS},
        }

    def import_bundle(self, bundle: dict[str, Any], *, merge: bool = True) -> dict[str, Any]:
        if bundle.get("format") != "uroot-dna-research-bundle":
            raise ValueError("not a uRoot DNA research bundle")
        version = str(bundle.get("schema_version", ""))
        if version and version != DNA_SCHEMA_VERSION:
            raise ValueError(f"unsupported DNA bundle schema_version {version!r}")
        self.ensure_layout()
        imported: dict[str, int] = {}
        skipped = 0
        collections = bundle.get("collections") or {}
        for name, id_field in COLLECTIONS.items():
            rows = collections.get(name) or []
            existing_ids = {str(r.get(id_field)) for r in self.load_collection(name)} if merge else set()
            count = 0
            for row in rows:
                rid = str(row.get(id_field, ""))
                if not rid:
                    continue
                if rid in existing_ids:
                    skipped += 1
                    continue
                self.save_record(name, row)
                existing_ids.add(rid)
                count += 1
            imported[name] = count
        return {"ok": True, "imported": imported, "skipped_duplicates": skipped}

    def delete_dna_layer(self) -> dict[str, Any]:
        if not self.dna_dir.exists():
            return {"deleted": False, "removed_files": 0, "note": "no dna-research directory present"}
        count = sum(1 for p in self.dna_dir.rglob("*") if p.is_file())
        shutil.rmtree(self.dna_dir)
        return {
            "deleted": True,
            "removed_files": count,
            "note": "已删除 dna-research 扩展目录；家谱人物、家庭、来源等主库数据未被修改。",
            "boundary": "此操作不覆盖磁盘物理块，也不删除用户另存的原始 CSV 或备份文件。",
        }

    def detach_person(self, person_ref: str) -> dict[str, Any]:
        """Remove links to a person from DNA records without touching genealogy."""
        changed: list[str] = []
        for collection in ("kits", "matches"):
            rows = self.load_collection(collection)
            for row in rows:
                if row.get("owner_person_ref") == person_ref:
                    row["owner_person_ref"] = None
                    self.save_record(collection, row)
                    changed.append(f"{collection}:{row.get('profile_id', row.get('match_id'))}")
                if row.get("linked_person_ref") == person_ref:
                    row["linked_person_ref"] = None
                    self.save_record(collection, row)
                    changed.append(f"{collection}:{row.get('match_id')}")
        return {"ok": True, "person_ref": person_ref, "changed": changed, "genealogy_modified": False}

    # -------------------------------------------------------------- raw guard
    @staticmethod
    def guard_raw_genotype_file(filename: str, content: bytes | str = b"") -> None:
        lower = filename.lower()
        if any(lower.endswith(ext) for ext in RAW_GENOTYPE_EXTENSIONS):
            raise ValueError(f"raw genotype/sequencing file rejected: {filename}")
        text = content.decode("utf-8", "ignore") if isinstance(content, bytes) else str(content)
        if any(token in text[:4096].lower() for token in ("allele1", "allele2", "genotype", "rsid")):
            raise ValueError("file content looks like raw genotype data; store it outside the vault in encrypted local storage")

    # ------------------------------------------------------------- encryption
    @staticmethod
    def _crypto():
        try:
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
        except ImportError as exc:  # pragma: no cover - dependency error path
            raise RuntimeError(
                "cryptography is required for encrypted DNA local storage; install requirements.txt. "
                "Refusing to fall back to plaintext."
            ) from exc
        return hashes, AESGCM, PBKDF2HMAC

    @classmethod
    def encrypt_bytes(cls, plaintext: bytes, password: str, *, iterations: int = 310_000) -> dict[str, Any]:
        if not password:
            raise ValueError("encryption password is required")
        if iterations < 100_000:
            raise ValueError("PBKDF2 iterations must be >= 100000")
        hashes, AESGCM, PBKDF2HMAC = cls._crypto()
        salt = os.urandom(16)
        nonce = os.urandom(12)
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations)
        key = kdf.derive(password.encode("utf-8"))
        ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
        return {
            "format": "uroot-dna-local-encrypted",
            "format_version": 1,
            "kdf": {"algorithm": "PBKDF2", "hash": "SHA-256", "iterations": iterations, "salt_b64": base64.b64encode(salt).decode("ascii")},
            "cipher": {"algorithm": "AES-GCM", "nonce_b64": base64.b64encode(nonce).decode("ascii")},
            "ciphertext_b64": base64.b64encode(ciphertext).decode("ascii"),
        }

    @classmethod
    def decrypt_bytes(cls, envelope: dict[str, Any], password: str) -> bytes:
        if envelope.get("format") != "uroot-dna-local-encrypted":
            raise ValueError("not a uRoot DNA encrypted envelope")
        kdf = envelope.get("kdf") or {}
        cipher = envelope.get("cipher") or {}
        if kdf.get("algorithm") != "PBKDF2" or kdf.get("hash") != "SHA-256" or cipher.get("algorithm") != "AES-GCM":
            raise ValueError("unsupported encryption parameters")
        iterations = int(kdf.get("iterations", 0))
        if iterations < 100_000:
            raise ValueError("weak KDF parameters rejected")
        hashes, AESGCM, PBKDF2HMAC = cls._crypto()
        salt = base64.b64decode(kdf["salt_b64"])
        nonce = base64.b64decode(cipher["nonce_b64"])
        if len(salt) != 16 or len(nonce) != 12:
            raise ValueError("invalid salt/nonce length")
        kdf_obj = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations)
        key = kdf_obj.derive(password.encode("utf-8"))
        try:
            return AESGCM(key).decrypt(nonce, base64.b64decode(envelope["ciphertext_b64"]), None)
        except Exception as exc:
            raise ValueError("decryption failed: wrong password or tampered ciphertext") from exc

    def write_encrypted(self, relpath: str, plaintext: bytes, password: str) -> Path:
        """Write an encrypted local file under dna-research/encrypted/ (never plaintext)."""
        self.ensure_layout()
        target = self.dna_dir / "encrypted" / Path(relpath).name
        envelope = self.encrypt_bytes(plaintext, password)
        target.write_text(json.dumps(envelope, ensure_ascii=False, indent=2), encoding="utf-8")
        return target

    def read_encrypted(self, relpath: str, password: str) -> bytes:
        target = self.dna_dir / "encrypted" / Path(relpath).name
        envelope = json.loads(target.read_text(encoding="utf-8"))
        return self.decrypt_bytes(envelope, password)
