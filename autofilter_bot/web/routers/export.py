import csv
import io
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies import get_db_session
from ..auth import get_current_user
from ...bot.db.requests import get_payment_history

router = APIRouter(
    prefix="/export",
    tags=["Export"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/payments.csv")
async def export_payments_csv(db: AsyncSession = Depends(get_db_session)):
    """
    Generates and streams a CSV file of the payment history.
    """
    payment_history = await get_payment_history(db)

    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(
        [
            "Subscription ID",
            "User ID",
            "Username",
            "Plan Title",
            "Plan Price",
            "Start Date",
            "End Date",
            "Approved By Admin ID",
        ]
    )

    # Write data rows
    for sub in payment_history:
        writer.writerow(
            [
                sub.id,
                sub.user.id if sub.user else "N/A",
                sub.user.username if sub.user else "N/A",
                sub.plan.title if sub.plan else "N/A",
                sub.plan.price if sub.plan else "N/A",
                sub.start_date.strftime("%Y-%m-%d %H:%M:%S"),
                sub.end_date.strftime("%Y-%m-%d %H:%M:%S"),
                sub.approved_by_id,
            ]
        )

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=payment_history.csv"},
    )
