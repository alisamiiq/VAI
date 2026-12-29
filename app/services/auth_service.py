"""Authentication, first-run administrator setup and session management."""
from __future__ import annotations

import contextlib
import contextvars
import json
import math
import re
import secrets
import threading
import time
from datetime import datetime, timedelta

from sqlalchemy import func, select, update

from app.core import security
from app.core.exceptions import AuthenticationError, ConflictError, SessionExpiredError, ValidationError
from app.core.permissions import ADMIN_ROLE, P, Principal
from app.models import College, Role, Student, StudentStatus, University, User, UserSession
from app.services.base import BaseService, clean
from app.utils.qrcode_svg import parse_student_qr

USERNAME_RE = re.compile(r"^[a-zA-Z0-9._-]{3,32}$")


def normalise_username(username: str) -> str:
    u = clean(username).lower()
    if not USERNAME_RE.match(u):
        raise ValidationError("Username must be 3-32 characters: letters, numbers, dot, dash or underscore.",
                              field="username")
    return u


def validate_name(name: str) -> str:
    n = clean(name)
    if len(n) < 2:
        raise ValidationError("Name is required.", field="name")
    return n[:120]


class AuthService(BaseService):
    _PRINCIPAL_TTL = 10.0          # seconds a validated principal is cached in memory
    _TOUCH_INTERVAL = 60           # seconds between last_seen writes
    _override_principal: contextvars.ContextVar[Principal | None] = contextvars.ContextVar(
        "vai_override_principal", default=None
    )

    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self._cache: dict[str, tuple[float, Principal]] = {}
        self._lock = threading.Lock()
        self._throttle: dict[str, list[float]] = {}   # per-username failure timestamps (in-process)

    # ---- first run ------------------------------------------------------
    def has_administrator(self) -> bool:
        with self.db.session() as s:
            q = (select(func.count(User.id)).join(Role)
                 .where(Role.name == ADMIN_ROLE))
            return (s.scalar(q) or 0) > 0

    def create_initial_administrator(self, name: str, username: str, password: str, confirm: str) -> None:
        name = validate_name(name)
        username = normalise_username(username)
        if password != confirm:
            raise ValidationError("Passwords do not match.", field="confirm")
        security.validate_password_strength(password)
        with self.db.session() as s:
            # Re-checked inside the transaction: the setup screen cannot be replayed.
            admin_role = s.scalar(select(Role).where(Role.name == ADMIN_ROLE))
            if admin_role is None:
                raise ConflictError("Administrator role is missing; database not initialised.")
            exists = s.scalar(select(func.count(User.id)).where(User.role_id == admin_role.id))
            if exists:
                raise ConflictError("An administrator already exists. Please sign in.")
            user = User(name=name, username=username, password_hash=security.hash_password(password),
                        role_id=admin_role.id)
            s.add(user)
            s.flush()
            self.audit(s, "user.created", actor=username, entity_type="user", entity_id=user.id,
                       details={"role": ADMIN_ROLE, "initial_setup": True})

    # ---- login / logout ---------------------------------------------------
    def login(self, username: str, password: str, *, client: str = "desktop") -> Principal:
        uname = clean(username).lower()
        if not uname or not password:
            raise AuthenticationError("Enter your username and password.")
        self._apply_throttle(uname)
        max_attempts = int(self.ctx.settings.value("max_login_attempts"))
        lockout = int(self.ctx.settings.value("lockout_minutes"))
        now = datetime.now()

        error: AuthenticationError | None = None
        with self.db.session() as s:
            # Rejections are captured (not raised) inside the transaction so that
            # failure counters and audit entries are committed.
            try:
                principal, token = self._attempt_login(s, uname, password, client, now, max_attempts, lockout)
            except AuthenticationError as exc:
                error = exc
        if error is not None:
            raise error

        self._throttle.pop(uname, None)
        self.ctx.tokens.set(token)
        with self._lock:
            self._cache[security.token_digest(token)] = (time.monotonic(), principal)
        return principal

    def _attempt_login(self, s, uname: str, password: str, client: str, now: datetime, max_attempts: int,
                       lockout: int) -> tuple[Principal, str]:
        user = s.scalar(select(User).where(User.username == uname))
        if user is None:
            security.burn_verification_time(password)
            self._record_failure(uname)
            self.audit(s, "auth.login_failed", actor=uname[:64], result="failure",
                       details={"reason": "invalid_credentials"})
            raise AuthenticationError("Invalid username or password.")

        if user.locked_until and user.locked_until > now:
            mins = max(1, int((user.locked_until - now).total_seconds() // 60) + 1)
            self.audit(s, "auth.login_failed", actor=uname, entity_type="user", entity_id=user.id,
                       result="failure", details={"reason": "locked"})
            raise AuthenticationError(f"Too many failed attempts. Try again in {mins} minute(s).")

        if not security.verify_password(user.password_hash, password):
            user.failed_attempts += 1
            reason = "invalid_credentials"
            if user.failed_attempts >= max_attempts:
                user.locked_until = now + timedelta(minutes=lockout * (2 ** min(3, user.failed_attempts // max_attempts - 1)))
                reason = "locked"
            self._record_failure(uname)
            self.audit(s, "auth.login_failed", actor=uname, entity_type="user", entity_id=user.id,
                       result="failure", details={"reason": reason})
            raise AuthenticationError("Invalid username or password.")

        if not user.is_active:
            self.audit(s, "auth.login_failed", actor=uname, entity_type="user", entity_id=user.id,
                       result="failure", details={"reason": "disabled"})
            raise AuthenticationError("This account is disabled. Contact your administrator.")
        if user.university_id is not None:
            uni = s.get(University, user.university_id)
            if uni is not None and not uni.is_active:
                raise AuthenticationError("تم إيقاف حساب هذه الجامعة مؤقتاً من قبل المطور.")
        if user.college_id is not None:
            col = s.get(College, user.college_id)
            if col is not None and not col.is_active:
                raise AuthenticationError("تم إيقاف هذا الحساب مؤقتاً من قبل الإدارة.")

        if security.needs_rehash(user.password_hash):
            user.password_hash = security.hash_password(password)
        user.failed_attempts = 0
        user.locked_until = None
        user.last_login_at = now

        token = security.new_session_token()
        timeout = int(self.ctx.settings.value("session_timeout_minutes"))
        session = UserSession(user_id=user.id, token_hash=security.token_digest(token), client=client[:120],
                              created_at=now, last_seen_at=now, expires_at=now + timedelta(hours=12))
        s.add(session)
        s.flush()
        self.audit(s, "auth.login", actor=uname, entity_type="user", entity_id=user.id,
                   details={"client": client, "idle_timeout_min": timeout})
        return self._principal_from(s, user, session.id), token

    def issue_token_login(self, username: str, password: str, *, client: str) -> tuple[str, Principal]:
        """Login variant for the HTTP API: returns the raw token to the caller."""
        principal = self.login(username, password, client=client)
        return self.ctx.tokens.get() or "", principal

    def verify_credentials(self, username: str, password: str, *, client: str = "telegram") -> Principal:
        """Verify username/password with full lockout, throttling & tenant checks (no web session)."""
        uname = clean(username).lower()
        if not uname or not password:
            raise AuthenticationError("Enter both username and password.")
        self._apply_throttle(uname)
        max_attempts = int(self.ctx.settings.value("max_login_attempts"))
        lockout = int(self.ctx.settings.value("lockout_minutes"))
        now = datetime.now()
        error: AuthenticationError | None = None
        principal: Principal | None = None
        with self.db.session() as s:
            try:
                user = s.scalar(select(User).where(User.username == uname))
                if user is None:
                    security.burn_verification_time(password)
                    self._record_failure(uname)
                    self.audit(s, "auth.login_failed", actor=uname[:64], result="failure",
                               details={"reason": "invalid_credentials", "client": client})
                    raise AuthenticationError("اسم المستخدم أو كلمة المرور غير صحيحة.")
                if user.locked_until and user.locked_until > now:
                    mins = max(1, int((user.locked_until - now).total_seconds() // 60) + 1)
                    self.audit(s, "auth.login_failed", actor=uname, entity_type="user", entity_id=user.id,
                               result="failure", details={"reason": "locked", "client": client})
                    raise AuthenticationError(f"تم قفل الحساب مؤقتاً بسبب محاولات خاطئة. حاول بعد {mins} دقيقة.")
                if not security.verify_password(user.password_hash, password):
                    user.failed_attempts += 1
                    reason = "invalid_credentials"
                    if user.failed_attempts >= max_attempts:
                        user.locked_until = now + timedelta(minutes=lockout * (2 ** min(3, user.failed_attempts // max_attempts - 1)))
                        reason = "locked"
                    self._record_failure(uname)
                    self.audit(s, "auth.login_failed", actor=uname, entity_type="user", entity_id=user.id,
                               result="failure", details={"reason": reason, "client": client})
                    raise AuthenticationError("اسم المستخدم أو كلمة المرور غير صحيحة.")
                if not user.is_active:
                    raise AuthenticationError("هذا الحساب معطّل. تواصل مع الإدارة.")
                if user.university_id is not None:
                    uni = s.get(University, user.university_id)
                    if uni is not None and not uni.is_active:
                        raise AuthenticationError("تم إيقاف حساب هذه الجامعة مؤقتاً من قبل المطور.")
                if user.college_id is not None:
                    col = s.get(College, user.college_id)
                    if col is not None and not col.is_active:
                        raise AuthenticationError("تم إيقاف حساب هذه الكلية مؤقتاً من قبل إدارة الجامعة.")
                if security.needs_rehash(user.password_hash):
                    user.password_hash = security.hash_password(password)
                user.failed_attempts = 0
                user.locked_until = None
                user.last_login_at = now
                principal = self._principal_from(s, user, None)
                self.audit(s, "auth.login", principal=principal, entity_type="user", entity_id=user.id,
                           details={"client": client})
            except AuthenticationError as exc:
                error = exc
        if error is not None or principal is None:
            raise error or AuthenticationError("اسم المستخدم أو كلمة المرور غير صحيحة.")
        self._throttle.pop(uname, None)
        return principal

    def login_by_qr(self, qr_payload: str, *, client: str = "web", create_session: bool = True,
                    remember_me: bool = False) -> Principal:
        """Sign in a student directly using their signed VAI Attendance QR Code."""
        raw = (qr_payload or "").strip()
        if not raw:
            raise AuthenticationError("Scan or enter your VAI Student QR Code.")
        secret = self.ctx.config.auth_secret or "VAI-QR-KEY"
        if not raw.upper().startswith("VAI:STU:"):
            raise AuthenticationError("Invalid QR code. Please scan your official VAI Student Attendance Card.")
        num, sig_ok = parse_student_qr(raw, secret=secret, allow_legacy_fallback=False)
        if num and not sig_ok:
            import hmac as _hmac
            with self.db.session() as s:
                st_chk = s.scalar(select(Student).where(func.lower(Student.student_number) == num.lower()))
                if st_chk is not None and st_chk.qr_payload and _hmac.compare_digest(st_chk.qr_payload.strip(), raw.strip()):
                    sig_ok = True
        throttle_key = f"__qr__:{(num or 'invalid').lower()}"
        self._apply_throttle(throttle_key)
        if not num or not sig_ok:
            self._record_failure(throttle_key)
            raise AuthenticationError("QR signature verification failed. Please use a valid VAI card.")

        now = datetime.now()
        with self.db.session() as s:
            st = s.scalar(select(Student).where(func.lower(Student.student_number) == num.lower()))
            if st is None:
                self._record_failure(throttle_key)
                raise AuthenticationError("Student record not found for this QR code.")
            if st.status != StudentStatus.ACTIVE:
                raise AuthenticationError("Student account is not active.")

            st_col_id = (
                st.department.college_id
                if st.department is not None
                else (st.section.department.college_id if (st.section and st.section.department) else None)
            )
            st_uni_id = None
            if st_col_id is not None:
                col = s.get(College, st_col_id)
                if col is not None:
                    st_uni_id = col.university_id
                    if not col.is_active:
                        raise AuthenticationError("تم إيقاف حساب هذه الكلية مؤقتاً.")
                    if col.university and not col.university.is_active:
                        raise AuthenticationError("تم إيقاف حساب هذه الجامعة مؤقتاً.")

            uname = st.student_number.strip().lower()
            stu_role = s.scalar(select(Role).where(Role.name == "Student"))
            if stu_role is None:
                raise AuthenticationError("Student role is not configured.")
            user = s.scalar(select(User).where(User.username == uname))
            if user is None:
                user = User(
                    name=st.full_name,
                    username=uname,
                    password_hash=security.hash_password(secrets.token_urlsafe(24)),
                    role_id=stu_role.id,
                    university_id=st_uni_id,
                    college_id=st_col_id,
                    is_active=True,
                )
                s.add(user)
                s.flush()
            else:
                if user.role_id != stu_role.id:
                    raise AuthenticationError("QR login is only allowed for student accounts.")
                if not user.is_active:
                    raise AuthenticationError("This account is disabled. Contact your administrator.")
                if st_col_id is not None and user.college_id is None:
                    user.college_id = st_col_id
                    user.university_id = st_uni_id

            user.last_login_at = now
            token: str | None = None
            sess_id: int | None = None
            if create_session:
                token = security.new_session_token()
                ttl = timedelta(days=30) if remember_me else timedelta(hours=12)
                session = UserSession(
                    user_id=user.id, token_hash=security.token_digest(token),
                    client=f"{client}:qr"[:120], created_at=now, last_seen_at=now,
                    expires_at=now + ttl,
                )
                s.add(session)
                s.flush()
                sess_id = session.id
            principal = self._principal_from(s, user, sess_id)
            self.audit(s, "auth.login_qr", principal=principal, entity_type="user", entity_id=user.id,
                       details={"student_number": st.student_number, "client": client})
        self._throttle.pop(throttle_key, None)
        if token is not None:
            self.ctx.tokens.set(token)
        return principal

    def issue_token_qr_login(self, qr_payload: str, *, client: str = "web",
                             remember_me: bool = False) -> tuple[str, Principal]:
        principal = self.login_by_qr(qr_payload, client=client, remember_me=remember_me)
        return self.ctx.tokens.get() or "", principal

    def login_by_face(self, descriptor: list[float], *, client: str = "web", create_session: bool = True,
                      remember_me: bool = False, threshold: float = 0.54) -> Principal:
        """Sign in an enrolled student directly using their 128-D face descriptor."""
        from app.services.student_service import _parse_stored_descriptors, _validate_face_descriptor

        probe = _validate_face_descriptor(descriptor)
        throttle_key = f"__face_login__:{client}"
        self._apply_throttle(throttle_key)

        now = datetime.now()
        with self.db.session() as s:
            candidates = list(s.scalars(
                select(Student).where(
                    Student.status == StudentStatus.ACTIVE,
                    Student.face_descriptor.is_not(None),
                )
            ))
            best_dist = float("inf")
            second_dist = float("inf")
            best_st: Student | None = None
            for cand in candidates:
                templates = _parse_stored_descriptors(cand.face_descriptor)
                if not templates:
                    continue
                dist = min(
                    math.sqrt(sum((a - b) ** 2 for a, b in zip(probe, stored)))
                    for stored in templates
                )
                if dist < best_dist:
                    second_dist = best_dist
                    best_dist = dist
                    best_st = cand
                elif dist < second_dist:
                    second_dist = dist

            if (
                best_st is None
                or best_dist > threshold
                or (second_dist < float("inf") and (second_dist - best_dist) < 0.05)
            ):
                self._record_failure(throttle_key)
                raise AuthenticationError(
                    "لم يتم التعرف على الوجه. تأكد من تسجيل بصمة وجهك لدى الإدارة أو سجّل الدخول عبر بطاقة QR."
                )

            st_col_id = (
                best_st.department.college_id
                if best_st.department is not None
                else (best_st.section.department.college_id if (best_st.section and best_st.section.department) else None)
            )
            st_uni_id = None
            if st_col_id is not None:
                col = s.get(College, st_col_id)
                if col is not None:
                    st_uni_id = col.university_id
                    if not col.is_active:
                        raise AuthenticationError("تم إيقاف حساب هذه الكلية مؤقتاً.")
                    if col.university and not col.university.is_active:
                        raise AuthenticationError("تم إيقاف حساب هذه الجامعة مؤقتاً.")

            uname = best_st.student_number.strip().lower()
            stu_role = s.scalar(select(Role).where(Role.name == "Student"))
            if stu_role is None:
                raise AuthenticationError("Student role is not configured.")
            user = s.scalar(select(User).where(User.username == uname))
            if user is None:
                user = User(
                    name=best_st.full_name,
                    username=uname,
                    password_hash=security.hash_password(secrets.token_urlsafe(24)),
                    role_id=stu_role.id,
                    university_id=st_uni_id,
                    college_id=st_col_id,
                    is_active=True,
                )
                s.add(user)
                s.flush()
            else:
                if user.role_id != stu_role.id:
                    raise AuthenticationError("Face login is only allowed for student accounts.")
                if not user.is_active:
                    raise AuthenticationError("This account is disabled. Contact your administrator.")
                if st_col_id is not None and user.college_id is None:
                    user.college_id = st_col_id
                    user.university_id = st_uni_id

            user.last_login_at = now
            token: str | None = None
            sess_id: int | None = None
            if create_session:
                token = security.new_session_token()
                ttl = timedelta(days=30) if remember_me else timedelta(hours=12)
                session = UserSession(
                    user_id=user.id, token_hash=security.token_digest(token),
                    client=f"{client}:face"[:120], created_at=now, last_seen_at=now,
                    expires_at=now + ttl,
                )
                s.add(session)
                s.flush()
                sess_id = session.id
            principal = self._principal_from(s, user, sess_id)
            self.audit(s, "auth.login_face", principal=principal, entity_type="user", entity_id=user.id,
                       details={"student_number": best_st.student_number, "client": client,
                                "distance": round(best_dist, 4)})
        self._throttle.pop(throttle_key, None)
        if token is not None:
            self.ctx.tokens.set(token)
        return principal

    def issue_token_face_login(self, descriptor: list[float], *, client: str = "web",
                               remember_me: bool = False) -> tuple[str, Principal]:
        principal = self.login_by_face(descriptor, client=client, remember_me=remember_me)
        return self.ctx.tokens.get() or "", principal

    def logout(self) -> None:
        token = self.ctx.tokens.get()
        if not token:
            return
        digest = security.token_digest(token)
        with self.db.session() as s:
            sess = s.scalar(select(UserSession).where(UserSession.token_hash == digest))
            if sess and sess.revoked_at is None:
                sess.revoked_at = datetime.now()
                self.audit(s, "auth.logout", actor=sess.user.username, entity_type="user", entity_id=sess.user_id)
        with self._lock:
            self._cache.pop(digest, None)
        self.ctx.tokens.set(None)

    # ---- session validation ------------------------------------------------
    @staticmethod
    def _is_tenant_active(s, user: User) -> bool:
        if user.university_id is not None:
            uni = s.get(University, user.university_id)
            if uni is not None and not uni.is_active:
                return False
        if user.college_id is not None:
            col = s.get(College, user.college_id)
            if col is not None and not col.is_active:
                return False
        return True

    @contextlib.contextmanager
    def run_as_user(self, user_id: int):
        """Temporarily execute service calls under ``user_id`` (for Telegram / internal automation)."""
        with self.db.session() as s:
            user = s.get(User, user_id)
            if user is None or not user.is_active or not self._is_tenant_active(s, user):
                raise AuthenticationError("Account is disabled or does not exist.")
            principal = self._principal_from(s, user, None)
        tok = self._override_principal.set(principal)
        try:
            yield principal
        finally:
            self._override_principal.reset(tok)

    def current_principal(self) -> Principal:
        override = self._override_principal.get()
        if override is not None:
            return override
        token = self.ctx.tokens.get()
        if not token:
            raise SessionExpiredError("Please sign in.")
        digest = security.token_digest(token)
        with self._lock:
            cached = self._cache.get(digest)
            if cached and time.monotonic() - cached[0] < self._PRINCIPAL_TTL:
                return cached[1]

        now = datetime.now()
        timeout = timedelta(minutes=int(self.ctx.settings.value("session_timeout_minutes")))
        with self.db.session() as s:
            sess = s.scalar(select(UserSession).where(UserSession.token_hash == digest))
            is_remembered = bool(sess is not None and (sess.expires_at - sess.created_at) > timedelta(days=1))
            invalid = (sess is None or sess.revoked_at is not None or sess.expires_at <= now
                       or not sess.user.is_active or not self._is_tenant_active(s, sess.user)
                       or (not is_remembered and now - sess.last_seen_at > timeout))
            if invalid:
                if sess is not None and sess.revoked_at is None:
                    sess.revoked_at = now
                    self.audit(s, "auth.session_expired", actor=sess.user.username, entity_type="user",
                               entity_id=sess.user_id)
                principal = None
            else:
                if (now - sess.last_seen_at).total_seconds() > self._TOUCH_INTERVAL:
                    sess.last_seen_at = now
                principal = self._principal_from(s, sess.user, sess.id)
        if principal is None:
            with self._lock:
                self._cache.pop(digest, None)
            self.ctx.tokens.set(None)
            raise SessionExpiredError("Your session has expired. Please sign in again.")
        now_m = time.monotonic()
        with self._lock:
            if len(self._cache) > 512:
                self._cache = {k: v for k, v in self._cache.items() if now_m - v[0] < self._PRINCIPAL_TTL}
            self._cache[digest] = (now_m, principal)
        return principal

    def touch(self) -> None:
        """Mark user activity (keeps the idle timer alive)."""
        token = self.ctx.tokens.get()
        if not token:
            return
        with self.db.session() as s:
            sess = s.scalar(select(UserSession).where(UserSession.token_hash == security.token_digest(token)))
            if sess and sess.revoked_at is None:
                sess.last_seen_at = datetime.now()

    def invalidate_cache(self) -> None:
        with self._lock:
            self._cache.clear()

    def change_own_password(self, current: str, new: str, confirm: str) -> None:
        p = self.principal()
        if new != confirm:
            raise ValidationError("Passwords do not match.", field="confirm")
        security.validate_password_strength(new)
        with self.db.session() as s:
            user = s.get(User, p.user_id)
            if user is None or not security.verify_password(user.password_hash, current):
                raise ValidationError("Current password is incorrect.", field="current")
            now = datetime.now()
            user.password_hash = security.hash_password(new)
            user.password_changed_at = now
            # Revoke all other sessions of this user across other devices/tabs.
            q = update(UserSession).where(UserSession.user_id == user.id, UserSession.revoked_at.is_(None))
            if p.session_id is not None:
                q = q.where(UserSession.id != p.session_id)
            s.execute(q.values(revoked_at=now))
            self.audit(s, "user.password_changed", principal=p, entity_type="user", entity_id=user.id,
                       details={"self_service": True})
        self.invalidate_cache()

    # ---- helpers ------------------------------------------------------------
    @staticmethod
    def _principal_from(s, user: User, session_id: int | None) -> Principal:
        uni_pred = User.university_id == user.university_id if user.university_id is not None else User.university_id.is_(None)
        col_pred = User.college_id == user.college_id if user.college_id is not None else User.college_id.is_(None)
        primary_id = s.scalar(
            select(User.id).join(Role).where(Role.name == ADMIN_ROLE, uni_pred, col_pred)
            .order_by(User.id.asc()).limit(1)
        )
        return Principal(
            user_id=user.id, username=user.username, name=user.name, role=user.role.name,
            permissions=user.role.permission_codes, session_id=session_id,
            is_primary=(primary_id is not None and user.id == primary_id),
            university_id=user.university_id,
            college_id=user.college_id,
        )

    def _record_failure(self, uname: str) -> None:
        now_m = time.monotonic()
        with self._lock:
            if len(self._throttle) >= 1024 and uname not in self._throttle:
                # Evict stale entries before accepting new keys (prevents memory exhaustion).
                self._throttle = {
                    k: [t for t in ts if now_m - t < 300]
                    for k, ts in self._throttle.items()
                    if any(now_m - t < 300 for t in ts)
                }
                if len(self._throttle) >= 1024:
                    self._throttle.pop(next(iter(self._throttle)))
            self._throttle.setdefault(uname, []).append(now_m)

    def _apply_throttle(self, uname: str) -> None:
        """Progressive in-process delay against rapid guessing (also for unknown users)."""
        now_m = time.monotonic()
        with self._lock:
            window = [t for t in self._throttle.get(uname, []) if now_m - t < 300]
            if window:
                self._throttle[uname] = window
            else:
                self._throttle.pop(uname, None)
            count = len(window)
        if count >= 15:
            raise AuthenticationError("Too many attempts. Please wait a few minutes.")
        if count >= 3:
            time.sleep(min(4.0, 0.5 * (count - 2)))


__all__ = ["AuthService", "normalise_username", "validate_name", "P"]
