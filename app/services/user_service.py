"""Account management (requires ``manage_users``)."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, or_, select, update

from app.core import security
from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import ADMIN_ROLE, P
from app.models import Permission, Role, Section, Subject, User, UserSession, role_permissions
from app.services import scope
from app.services.auth_service import normalise_username, validate_name
from app.services.base import BaseService, clean


def _user_dict(u: User, primary_id: int | None = None, subjects: list[dict] | None = None) -> dict:
    subj_list = list(subjects or [])
    return {
        "id": u.id, "name": u.name, "username": u.username, "role_id": u.role_id, "role": u.role.name,
        "is_active": u.is_active, "status": "Active" if u.is_active else "Disabled",
        "is_primary": u.id == primary_id,
        "subject_ids": [x["id"] for x in subj_list],
        "subjects": subj_list,
        "last_login_at": u.last_login_at, "created_at": u.created_at,
        "locked": bool(u.locked_until and u.locked_until > datetime.now()),
    }


class UserService(BaseService):
    @staticmethod
    def _primary_admin_id(s, p=None) -> int | None:
        """The first Administrator within the caller's exact tenant scope."""
        q = select(User.id).join(Role).where(Role.name == ADMIN_ROLE)
        if p is not None:
            uni_pred = User.university_id == p.university_id if p.university_id is not None else User.university_id.is_(None)
            col_pred = User.college_id == p.college_id if p.college_id is not None else User.college_id.is_(None)
            q = q.where(uni_pred, col_pred)
        return s.scalar(q.order_by(User.id.asc()).limit(1))

    def _guard_primary(self, s, target_id: int, p, *, allow_self_edit: bool = False) -> None:
        primary_id = self._primary_admin_id(s, p)
        if primary_id is not None and target_id == primary_id:
            if not (allow_self_edit and p.user_id == primary_id):
                raise PermissionDeniedError("primary_administrator_protected")

    def list_users(self, search: str = "", role_id: int | None = None, status: str | None = None,
                   *, include_students: bool = False) -> list[dict]:
        p = self.authorize(P.MANAGE_USERS)
        with self.db.session() as s:
            primary_id = self._primary_admin_id(s, p)
            q = select(User).join(Role).where(scope.user_tenant_filter(s, p)).order_by(User.id.asc())
            if not include_students:
                q = q.where(Role.name != "Student")
            if search := clean(search):
                like = f"%{search}%"
                q = q.where(or_(User.name.ilike(like), User.username.ilike(like)))
            if role_id:
                q = q.where(User.role_id == role_id)
            if status == "active":
                q = q.where(User.is_active.is_(True))
            elif status == "disabled":
                q = q.where(User.is_active.is_(False))
            users = list(s.scalars(q).unique())
            uids = [u.id for u in users]
            subj_map: dict[int, list[dict]] = {}
            if uids:
                for subj in s.scalars(
                    select(Subject)
                    .where(scope.subject_tenant_filter(s, p), Subject.instructor_user_id.in_(uids))
                    .order_by(Subject.code)
                ):
                    if subj.instructor_user_id:
                        subj_map.setdefault(subj.instructor_user_id, []).append({
                            "id": subj.id, "code": subj.code, "name": subj.name,
                        })
            return [_user_dict(u, primary_id, subj_map.get(u.id)) for u in users]

    def list_instructors(self) -> list[dict]:
        """Accounts that can teach (used to assign subjects/lectures)."""
        p = self.authorize_any(P.MANAGE_SUBJECTS, P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES,
                               P.RECORD_ATTENDANCE, P.MANAGE_USERS)
        with self.db.session() as s:
            perm_uids = set(s.scalars(
                select(User.id).join(Role).join(role_permissions).join(Permission)
                .where(
                    User.is_active.is_(True),
                    Role.name != "Student",
                    Permission.code.in_((P.VIEW_ASSIGNED_SUBJECTS, P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE)),
                    scope.user_tenant_filter(s, p),
                )
            ))
            assigned_uids = set(s.scalars(
                select(Subject.instructor_user_id)
                .where(Subject.instructor_user_id.is_not(None), scope.subject_tenant_filter(s, p))
            ))
            target_uids = perm_uids | assigned_uids
            if not target_uids:
                return []
            q = (select(User).join(Role)
                 .where(User.id.in_(target_uids), User.is_active.is_(True), Role.name != "Student",
                        scope.user_tenant_filter(s, p))
                 .order_by(User.name))
            return [{"id": u.id, "name": u.name, "username": u.username, "role": u.role.name}
                    for u in s.scalars(q).unique()]

    def username_available(self, username: str, exclude_id: int | None = None) -> bool:
        self.authorize(P.MANAGE_USERS)
        uname = normalise_username(username)
        with self.db.session() as s:
            q = select(User.id).where(User.username == uname)
            if exclude_id:
                q = q.where(User.id != exclude_id)
            return s.scalar(q) is None

    def create_user(self, name: str, username: str, password: str, role_id: int,
                    *, subject_ids: list[int] | None = None, new_subjects: list[dict] | None = None) -> dict:
        p = self.authorize(P.MANAGE_USERS)
        name = validate_name(name)
        uname = normalise_username(username)
        security.validate_password_strength(password)
        with self.db.session() as s:
            role = self._role(s, role_id)
            if s.scalar(select(User.id).where(User.username == uname)) is not None:
                raise ConflictError(f"The username \"{uname}\" is already taken.", field="username")
            user = User(
                name=name, username=uname, password_hash=security.hash_password(password),
                role_id=role.id, university_id=p.university_id, college_id=p.college_id,
            )
            s.add(user)
            s.flush()
            self._sync_user_subjects(
                s, p, user, subject_ids=subject_ids, new_subjects=new_subjects, replace_existing=False,
            )
            s.refresh(user)
            subjs = [
                {"id": x.id, "code": x.code, "name": x.name}
                for x in s.scalars(
                    select(Subject).where(scope.subject_tenant_filter(s, p), Subject.instructor_user_id == user.id)
                    .order_by(Subject.code)
                )
            ]
            self.audit(s, "user.created", principal=p, entity_type="user", entity_id=user.id,
                       details={"username": uname, "role": role.name, "subjects": [x["code"] for x in subjs]})
            return _user_dict(user, self._primary_admin_id(s, p), subjs)

    def update_user(self, user_id: int, name: str, username: str, role_id: int,
                    new_password: str | None = None, *,
                    subject_ids: list[int] | None = None, new_subjects: list[dict] | None = None) -> dict:
        p = self.authorize(P.MANAGE_USERS)
        name = validate_name(name)
        uname = normalise_username(username)
        if new_password:
            security.validate_password_strength(new_password)
        with self.db.session() as s:
            self._guard_primary(s, user_id, p, allow_self_edit=True)
            user = self._user(s, user_id, p)
            role = self._role(s, role_id)
            if s.scalar(select(User.id).where(User.username == uname, User.id != user_id)) is not None:
                raise ConflictError(f"The username \"{uname}\" is already taken.", field="username")
            changes = {}
            if user.role_id != role.id:
                if user.id == p.user_id:
                    raise ValidationError("You cannot change your own role.", field="role_id")
                self._ensure_admin_remains(s, excluding=user.id, p=p)
                changes["role"] = [user.role.name, role.name]
            if user.username != uname:
                changes["username"] = [user.username, uname]
            if user.name != name:
                changes["name"] = True
            user.name, user.username, user.role_id = name, uname, role.id
            if new_password:
                user.password_hash = security.hash_password(new_password)
                user.password_changed_at = datetime.now()
                user.failed_attempts = 0
                user.locked_until = None
                if user.id != p.user_id:
                    self._revoke_sessions(s, user.id)
                changes["password_reset"] = True
            if subject_ids is not None or new_subjects:
                self._sync_user_subjects(
                    s, p, user, subject_ids=subject_ids, new_subjects=new_subjects,
                    replace_existing=(subject_ids is not None),
                )
                changes["subjects_updated"] = True
            s.flush()
            s.refresh(user)
            self.audit(s, "user.edited", principal=p, entity_type="user", entity_id=user.id, details=changes)
        self.ctx.auth.invalidate_cache()
        return self._get(user_id, p)

    def set_password(self, user_id: int, password: str, confirm: str) -> None:
        p = self.authorize(P.MANAGE_USERS)
        if password != confirm:
            raise ValidationError("Passwords do not match.", field="confirm")
        security.validate_password_strength(password)
        with self.db.session() as s:
            self._guard_primary(s, user_id, p, allow_self_edit=True)
            user = self._user(s, user_id, p)
            user.password_hash = security.hash_password(password)
            user.password_changed_at = datetime.now()
            user.failed_attempts = 0
            user.locked_until = None
            if user.id != p.user_id:
                self._revoke_sessions(s, user.id)
            self.audit(s, "user.password_changed", principal=p, entity_type="user", entity_id=user.id)
        self.ctx.auth.invalidate_cache()

    def set_active(self, user_id: int, active: bool) -> dict:
        p = self.authorize(P.MANAGE_USERS)
        with self.db.session() as s:
            self._guard_primary(s, user_id, p, allow_self_edit=False)
            user = self._user(s, user_id, p)
            if not active:
                if user.id == p.user_id:
                    raise ValidationError("You cannot disable your own account.")
                self._ensure_admin_remains(s, excluding=user.id, p=p)
                self._revoke_sessions(s, user.id)
            else:
                user.failed_attempts = 0
                user.locked_until = None
            user.is_active = active
            self.audit(s, "user.enabled" if active else "user.disabled", principal=p, entity_type="user",
                       entity_id=user.id, details={"username": user.username})
        self.ctx.auth.invalidate_cache()
        return self._get(user_id, p)

    def delete_user(self, user_id: int) -> None:
        from sqlalchemy import delete
        from app.models import NotificationRead, PushSubscription, TelegramLink
        p = self.authorize(P.MANAGE_USERS)
        with self.db.session() as s:
            self._guard_primary(s, user_id, p, allow_self_edit=False)
            user = self._user(s, user_id, p)
            if user.id == p.user_id:
                raise ValidationError("You cannot delete your own account.")
            self._ensure_admin_remains(s, excluding=user.id, p=p)
            uname = user.username
            s.execute(delete(UserSession).where(UserSession.user_id == user.id))
            s.execute(update(TelegramLink).where(TelegramLink.user_id == user.id)
                      .values(user_id=None, state="", state_data="{}"))
            s.execute(delete(PushSubscription).where(PushSubscription.user_id == user.id))
            s.execute(delete(NotificationRead).where(NotificationRead.user_id == user.id))
            s.delete(user)
            self.audit(s, "user.deleted", principal=p, entity_type="user", entity_id=user_id,
                       details={"username": uname})
        self.ctx.auth.invalidate_cache()

    # ---- helpers ---------------------------------------------------------
    def _sync_user_subjects(self, s, p, user: User, *, subject_ids: list[int] | None,
                            new_subjects: list[dict] | None, replace_existing: bool) -> None:
        """Assign existing subjects and/or create new subjects linked strictly to ``user``."""
        target_ids: set[int] = set()
        if subject_ids is not None:
            for raw in subject_ids:
                try:
                    target_ids.add(int(raw))
                except (TypeError, ValueError):
                    continue
            if replace_existing:
                for prev in s.scalars(
                    select(Subject).where(scope.subject_tenant_filter(s, p), Subject.instructor_user_id == user.id)
                ):
                    if prev.id not in target_ids:
                        prev.instructor_user_id = None
                        if (prev.instructor_name or "").strip() == user.name:
                            prev.instructor_name = ""
            if target_ids:
                for subj in s.scalars(
                    select(Subject).where(scope.subject_tenant_filter(s, p), Subject.id.in_(target_ids))
                ):
                    subj.instructor_user_id = user.id
                    subj.instructor_name = user.name

        if new_subjects:
            existing_codes = {
                (c or "").upper()
                for c in s.scalars(select(Subject.code).where(scope.subject_tenant_filter(s, p)))
            }
            seq = 1
            allowed_secs = scope.section_ids(s, p)
            for item in new_subjects:
                if not isinstance(item, dict):
                    continue
                s_name = clean(item.get("name"))[:160]
                if not s_name:
                    continue
                s_code = clean(item.get("code")).upper()[:24]
                if not s_code:
                    while f"SUB-{seq:02d}" in existing_codes:
                        seq += 1
                    s_code = f"SUB-{seq:02d}"
                    seq += 1
                elif s_code in existing_codes:
                    raise ConflictError(f"رمز المادة {s_code} موجود مسبقاً.", field="code")
                existing_codes.add(s_code)
                subj = Subject(
                    college_id=p.college_id,
                    code=s_code,
                    name=s_name,
                    instructor_user_id=user.id,
                    instructor_name=user.name,
                )
                raw_secs = item.get("section_ids") or []
                clean_sec_ids: list[int] = []
                for sid in raw_secs:
                    try:
                        sid_i = int(sid)
                    except (TypeError, ValueError):
                        continue
                    if allowed_secs is None or sid_i in allowed_secs:
                        clean_sec_ids.append(sid_i)
                if clean_sec_ids:
                    subj.sections = list(s.scalars(select(Section).where(Section.id.in_(clean_sec_ids))))
                s.add(subj)
                s.flush()

    def _get(self, user_id: int, p=None) -> dict:
        with self.db.session() as s:
            u = self._user(s, user_id, p)
            subjs = [
                {"id": x.id, "code": x.code, "name": x.name}
                for x in s.scalars(
                    select(Subject).where(scope.subject_tenant_filter(s, p), Subject.instructor_user_id == u.id)
                    .order_by(Subject.code)
                )
            ] if p is not None else []
            return _user_dict(u, self._primary_admin_id(s, p), subjs)

    @staticmethod
    def _user(s, user_id: int, p=None) -> User:
        q = select(User).where(User.id == user_id)
        if p is not None:
            uni_pred = User.university_id == p.university_id if p.university_id is not None else User.university_id.is_(None)
            col_pred = User.college_id == p.college_id if p.college_id is not None else User.college_id.is_(None)
            q = q.where(uni_pred, col_pred)
        user = s.scalar(q)
        if user is None:
            raise NotFoundError("Account not found.")
        return user

    @staticmethod
    def _role(s, role_id: int) -> Role:
        role = s.get(Role, role_id) if role_id else None
        if role is None:
            raise ValidationError("Select a role.", field="role_id")
        return role

    @staticmethod
    def _revoke_sessions(s, user_id: int) -> None:
        s.execute(update(UserSession).where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
                  .values(revoked_at=datetime.now()))

    @staticmethod
    def _ensure_admin_remains(s, *, excluding: int, p=None) -> None:
        """At least one other active account in the tenant must keep ``manage_users``."""
        q = (select(func.count(func.distinct(User.id))).join(Role).join(role_permissions).join(Permission)
             .where(Permission.code == P.MANAGE_USERS, User.is_active.is_(True), User.id != excluding))
        if p is not None:
            uni_pred = User.university_id == p.university_id if p.university_id is not None else User.university_id.is_(None)
            col_pred = User.college_id == p.college_id if p.college_id is not None else User.college_id.is_(None)
            q = q.where(uni_pred, col_pred)
        if not s.scalar(q):
            raise ValidationError("At least one active account must be able to manage users.")
