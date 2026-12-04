"""Business logic layer.

Every public method that touches protected data authorises the caller first
(``BaseService.authorize``). The UI hides what a user cannot do, but the
services are the real enforcement point — the same services back the optional
HTTP API, so direct calls are rejected exactly like UI calls.
"""
