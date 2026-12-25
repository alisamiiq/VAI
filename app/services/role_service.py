"""Role & permission management (RBAC editor)."""
from __future__ import annotations

from sqlalchemy import func, select

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import ADMIN_ROLE, CORE_SYSTEM_ROLES, P
from app.models import Permission, Role, User
from app.services import scope
from app.services.base import BaseService, clean


class RoleService(BaseService):
    def list_roles(self) -> list[dict]:
        p = self.authorize_any(P.MANAGE_USERS, P.MANAGE_ROLES)
        with self.db.session() as s:
            counts = dict(s.execute(
                select(User.role_id, func.count(User.id))
                .where(scope.user_tenant_filter(s, p))
                .group_by(User.role_id)
            ).all())
            return [{
                "id": r.id, "name": r.name, "description": r.description,
                "is_system": r.name in CORE_SYSTEM_ROLES,
                "locked": r.name in CORE_SYSTEM_ROLES,
                "permissions": sorted(r.permission_codes),
                "users": counts.get(r.id, 0),
            } for r in s.scalars(select(Role).order_by(Role.id))]

    def list_permissions(self) -> list[dict]:
        self.authorize_any(P.MANAGE_USERS, P.MANAGE_ROLES)
        with self.db.session() as s:
            return [{"code": p.code, "description": p.description}
                    for p in s.scalars(select(Permission).order_by(Permission.id))]

    def save_role(self, role_id: int | None, name: str, description: str, permissions: list[str]) -> None:
        p = self.authorize(P.MANAGE_ROLES)
        if not p.is_platform_developer:
            raise PermissionDeniedError("platform_developer_only")
        name = clean(name)
        if len(name) < 2:
            raise ValidationError("Role name is required.", field="name")
        with self.db.session() as s:
            dup = select(Role.id).where(func.lower(Role.name) == name.lower())
            if role_id:
                dup = dup.where(Role.id != role_id)
            if s.scalar(dup) is not None:
                raise ConflictError("A role with this name already exists.", field="name")
            perms = list(s.scalars(select(Permission).where(Permission.code.in_(permissions))))
            if role_id:
                role = s.get(Role, role_id)
                if role is None:
                    raise NotFoundError("Role not found.")
                if role.name in CORE_SYSTEM_ROLES:
                    if name != role.name:
                        raise ValidationError(f"The {role.name} role cannot be renamed.", field="name")
                    role.description = clean(description)
                    if role.name != ADMIN_ROLE:
                        role.permissions = perms
                else:
                    role.name, role.description, role.permissions = name, clean(description), perms
                    role.is_system = False
                action = "role.edited"
            else:
                role = Role(name=name, description=clean(description), is_system=False, permissions=perms)
                s.add(role)
                s.flush()
                action = "role.created"
            self.audit(s, action, principal=p, entity_type="role", entity_id=role.id,
                       details={"name": name, "permissions": sorted(x.code for x in role.permissions)})
        self.ctx.auth.invalidate_cache()

    def delete_role(self, role_id: int) -> None:
        p = self.authorize(P.MANAGE_ROLES)
        if not p.is_platform_developer:
            raise PermissionDeniedError("platform_developer_only")
        with self.db.session() as s:
            role = s.get(Role, role_id)
            if role is None:
                raise NotFoundError("Role not found.")
            if role.name in CORE_SYSTEM_ROLES:
                raise ValidationError("لا يمكن حذف الأدوار الأساسية للنظام (Administrator / Student).")
            used = int(s.scalar(select(func.count(User.id)).where(User.role_id == role_id)) or 0)
            if used:
                raise ConflictError(f"لا يمكن حذف هذا الدور لأنه مرتبط بـ ({used}) حساب حالياً. غيّر دور الحسابات أولاً أو احذفها.")
            name = role.name
            s.delete(role)
            self.audit(s, "role.deleted", principal=p, entity_type="role", entity_id=role_id, details={"name": name})
