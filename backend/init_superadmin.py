"""
初始化超级管理员账户
"""
import asyncio
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import AsyncSessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash
from sqlalchemy import select


async def create_superadmin():
    """创建超级管理员账户"""
    async with AsyncSessionLocal() as db:
        # 检查是否已存在超级管理员
        result = await db.execute(select(User).where(User.role == UserRole.SUPERADMIN))
        existing = result.scalar_one_or_none()

        if existing:
            print("⚠️  超级管理员已存在!")
            print(f"   用户名: {existing.username}")
            print(f"   邮箱: {existing.email}")
            confirm = input("是否删除并重新创建? (y/N): ")
            if confirm.lower() != 'y':
                print("操作已取消")
                return
            await db.delete(existing)
            await db.commit()

        # 获取用户信息
        print("\n======================================")
        print("  创建超级管理员账户")
        print("======================================\n")

        username = input("请输入用户名 [默认: admin]: ") or "admin"
        email = input("请输入邮箱 [默认: admin@example.com]: ") or "admin@example.com"
        password = input("请输入密码 [默认: admin123]: ") or "admin123"
        full_name = input("请输入姓名 [默认: 超级管理员]: ") or "超级管理员"

        # 创建超级管理员
        superadmin = User(
            username=username,
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            role=UserRole.SUPERADMIN,
            is_active=True
        )
        db.add(superadmin)
        await db.commit()

        print("\n✅ 超级管理员创建成功!")
        print("\n登录信息:")
        print(f"  用户名: {username}")
        print(f"  邮箱: {email}")
        print(f"  密码: {password}")
        print(f"  角色: {UserRole.SUPERADMIN.value}")
        print("\n请妥善保管登录信息!")


if __name__ == "__main__":
    asyncio.run(create_superadmin())
