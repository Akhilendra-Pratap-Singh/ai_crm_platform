from math import ceil

from app.schemas.common import PaginationMeta


def build_pagination_meta(*, page: int, limit: int, total: int) -> PaginationMeta:
    total_pages = ceil(total / limit) if limit else 0
    return PaginationMeta(page=page, limit=limit, total=total, total_pages=total_pages)
