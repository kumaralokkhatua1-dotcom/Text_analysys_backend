import hashlib
import json


def generate_payload_hash(texts: list[str]) -> str:
    """
    Generate a deterministic SHA-256 hash
    for the request payload.
    """
    payload = json.dumps(
        texts,
        sort_keys=True,
    )

    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
