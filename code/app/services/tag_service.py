"""Tag normalization and listing."""
import re
from typing import List

from app.errors import ValidationFailed
from app.repositories import tag_repo

MAX_TAGS = 10
MAX_TAG_LEN = 30
_TAG_RE = re.compile(r"^[a-z0-9_\- ]+$")


def normalize(names: List[str]) -> List[str]:
    result: List[str] = []
    for raw in names or []:
        name = (raw or "").strip().lower()
        if not name:
            continue
        if len(name) > MAX_TAG_LEN:
            raise ValidationFailed(f"Tag '{name[:10]}...' is longer than {MAX_TAG_LEN} characters", "tags")
        if not _TAG_RE.match(name):
            raise ValidationFailed(
                "Tags may contain only letters, digits, hyphens, underscores and spaces", "tags")
        if name not in result:
            result.append(name)
    if len(result) > MAX_TAGS:
        raise ValidationFailed(f"A bookmark can have at most {MAX_TAGS} tags", "tags")
    return result


def list_with_counts(conn) -> List[dict]:
    return tag_repo.all_with_counts(conn)
