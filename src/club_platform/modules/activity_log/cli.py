from club_platform.config import get_settings
from club_platform.database import get_engine
from club_platform.modules.activity_log.purge import purge_old_activity_log


def main() -> None:
    result = purge_old_activity_log(
        get_engine(),
        budget_seconds=get_settings().activity_log_purge_budget_seconds,
    )
    print(
        " ".join(
            (
                f"deleted_rows={result.deleted_rows}",
                f"batches={result.batches}",
                f"elapsed_seconds={result.elapsed_seconds:.3f}",
            )
        )
    )
