from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.types import User as TelegramUser, Message
from sqlalchemy import update, select, or_, and_, func

from .models import User, Admin, File, PremiumPlan, PremiumUser


async def upsert_user(session: AsyncSession, user: TelegramUser):
    """
    Adds a new user to the database or updates the existing one.
    """
    db_user = User(
        id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
    )
    await session.merge(db_user)
    await session.commit()


async def is_admin(session: AsyncSession, user_id: int) -> bool:
    """Checks if a user is an admin."""
    admin = await session.get(Admin, user_id)
    return admin is not None


async def add_file(session: AsyncSession, message: Message) -> int:
    """Adds a file to the database and returns its ID."""
    if message.video:
        file_id = message.video.file_id
        file_name = message.video.file_name
        file_type = "video"
    elif message.document:
        file_id = message.document.file_id
        file_name = message.document.file_name
        file_type = "document"
    elif message.audio:
        file_id = message.audio.file_id
        file_name = message.audio.file_name
        file_type = "audio"
    else:
        return 0

    new_file = File(
        file_id=file_id,
        file_name=file_name,
        file_type=file_type,
        caption=message.caption,
        added_by_id=message.from_user.id,
        rights_confirmed=False,
    )
    session.add(new_file)
    await session.commit()
    await session.refresh(new_file)
    return new_file.id


async def confirm_file_rights(session: AsyncSession, file_db_id: int):
    """Sets the rights_confirmed flag to True for a given file."""
    stmt = update(File).where(File.id == file_db_id).values(rights_confirmed=True)
    await session.execute(stmt)
    await session.commit()


async def search_files(session: AsyncSession, query: str) -> list[File]:
    """Searches for files by query in file_name and caption."""
    stmt = (
        select(File)
        .where(
            File.rights_confirmed == True,
            or_(File.file_name.ilike(f"%{query}%"), File.caption.ilike(f"%{query}%")),
        )
        .limit(10)
    )
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_file_by_id(session: AsyncSession, file_db_id: int) -> File | None:
    """Gets a single file by its database ID."""
    return await session.get(File, file_db_id)


async def is_premium_user(session: AsyncSession, user_id: int) -> bool:
    """Checks if a user has an active premium subscription."""
    user = await session.get(User, user_id)
    if not user:
        return False

    if not user.is_premium or not user.premium_until:
        return False

    return user.premium_until > datetime.now()


# --- Premium Plan Management ---


async def add_premium_plan(
    session: AsyncSession, title: str, price: float, valid_days: int
) -> PremiumPlan:
    """Adds a new premium plan to the database."""
    new_plan = PremiumPlan(title=title, price=price, valid_days=valid_days)
    session.add(new_plan)
    await session.commit()
    return new_plan


async def delete_premium_plan(session: AsyncSession, plan_id: int) -> bool:
    """Deletes a premium plan from the database."""
    plan = await session.get(PremiumPlan, plan_id)
    if plan:
        await session.delete(plan)
        await session.commit()
        return True
    return False


async def get_all_plans(session: AsyncSession) -> list[PremiumPlan]:
    """Gets all premium plans from the database."""
    result = await session.execute(select(PremiumPlan).order_by(PremiumPlan.price))
    return result.scalars().all()


async def get_plan_by_id(session: AsyncSession, plan_id: int) -> PremiumPlan | None:
    """Gets a single premium plan by its ID."""
    return await session.get(PremiumPlan, plan_id)


async def grant_premium(
    session: AsyncSession, user_id: int, plan_id: int, admin_id: int
) -> bool:
    """Grants premium access to a user based on a plan."""
    user = await session.get(User, user_id)
    plan = await session.get(PremiumPlan, plan_id)
    if not user or not plan:
        return False

    # Update user's premium status
    user.is_premium = True
    user.premium_until = datetime.now() + timedelta(days=plan.valid_days)

    # Create a record of the premium subscription
    new_subscription = PremiumUser(
        user_id=user_id,
        plan_id=plan_id,
        start_date=datetime.now(),
        end_date=user.premium_until,
        approved_by_id=admin_id,
    )
    session.add(new_subscription)
    await session.commit()
    return True


async def get_expiring_users(session: AsyncSession) -> list[User]:
    """Gets users whose premium subscription expires in 3 days."""
    three_days_from_now = datetime.now() + timedelta(days=3)
    stmt = select(User).where(
        and_(
            User.is_premium == True,
            User.premium_until <= three_days_from_now,
            User.premium_until > datetime.now(),
        )
    )
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_expired_users(session: AsyncSession) -> list[User]:
    """Gets users whose premium subscription has expired."""
    stmt = select(User).where(
        and_(User.is_premium == True, User.premium_until <= datetime.now())
    )
    result = await session.execute(stmt)
    return result.scalars().all()


async def revoke_premium(session: AsyncSession, user_id: int):
    """Revokes a user's premium status."""
    stmt = update(User).where(User.id == user_id).values(is_premium=False)
    await session.execute(stmt)
    await session.commit()


# --- Statistics ---


async def count_total_users(session: AsyncSession) -> int:
    """Counts the total number of users in the database."""
    result = await session.execute(select(func.count(User.id)))
    return result.scalar_one()


async def count_premium_users(session: AsyncSession) -> int:
    """Counts the number of active premium users."""
    stmt = select(func.count(User.id)).where(
        and_(User.is_premium == True, User.premium_until > datetime.now())
    )
    result = await session.execute(stmt)
    return result.scalar_one()


async def count_daily_joins(session: AsyncSession) -> int:
    """Counts users who joined in the last 24 hours."""
    one_day_ago = datetime.now() - timedelta(days=1)
    stmt = select(func.count(User.id)).where(User.join_date >= one_day_ago)
    result = await session.execute(stmt)
    return result.scalar_one()


from sqlalchemy.orm import joinedload

async def count_total_files(session: AsyncSession) -> int:
    """Counts the total number of confirmed files."""
    stmt = select(func.count(File.id)).where(File.rights_confirmed == True)
    result = await session.execute(stmt)
    return result.scalar_one()


async def get_all_user_ids(session: AsyncSession) -> list[int]:
    """Gets all user IDs from the database."""
    result = await session.execute(select(User.id))
    return result.scalars().all()

async def get_payment_history(session: AsyncSession) -> list[PremiumUser]:
    """Gets all premium subscription records, with user and plan details."""
    result = await session.execute(
        select(PremiumUser)
        .options(joinedload(PremiumUser.user), joinedload(PremiumUser.plan))
        .order_by(PremiumUser.start_date.desc())
    )
    return result.scalars().all()
