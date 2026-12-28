"""Check the Keycloak behaviour that lessons 2, 6, 7 and 8 describe, against a real server.

Written for Keycloak 26.8.4. It builds a throwaway realm with a random name, asserts what the lessons
say about it, and deletes it. Run it only against a local test server, never one that holds real users.
This is test code. It is not a production setup: it drives the login form itself over plain HTTP, and it
signs in as the administrator with the password grant, which RFC 9700 says real clients MUST NOT use.

    KEYCLOAK_ADMIN_PASSWORD=<your test password> KEYCLOAK_URL=http://127.0.0.1:8180 \
        python3 access-control/code/keycloak_checks.py

It prints SKIP, and claims nothing, when no password or server is available or the version differs.
"""
import base64
import hashlib
from http import cookiejar as http_cookies
import json
import os
import re
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION = "26.8.4"
URL = os.environ.get("KEYCLOAK_URL", "http://127.0.0.1:8080").rstrip("/")
ADMIN = os.environ.get("KEYCLOAK_ADMIN_USER", "admin")
PASSWORD = os.environ.get("KEYCLOAK_ADMIN_PASSWORD")
REALM = "acl-check-" + secrets.token_hex(4)
REDIRECT = "http://localhost:9/callback"          # nothing listens here; the code is read from the redirect


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def opener(*extra):
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), *extra)


def http(method, url, bearer=None, body=None, form=None, via=None):
    headers, data = {}, None
    if bearer:
        headers["Authorization"] = "Bearer " + bearer
    if body is not None:
        data, headers["Content-Type"] = json.dumps(body).encode(), "application/json"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with (via or opener()).open(request, timeout=30) as reply:
            status, raw, head = reply.status, reply.read(), reply.headers
    except urllib.error.HTTPError as error:
        status, raw, head = error.code, error.read(), error.headers
    text = raw.decode(errors="replace")
    try:
        return status, json.loads(text), head
    except ValueError:
        return status, text, head


def admin_token():
    status, reply, _ = http("POST", URL + "/realms/master/protocol/openid-connect/token", form={
        "grant_type": "password", "client_id": "admin-cli", "username": ADMIN, "password": PASSWORD})
    assert status == 200, ("admin login failed", status, reply)
    return reply["access_token"]


def admin(method, path, body=None):
    status, reply, _ = http(method, URL + "/admin/realms" + path, admin_token(), body)
    assert status < 300, (method, path, status, reply)
    return reply


def claims(token):
    part = token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def token_endpoint(form, bearer=None):
    status, reply, _ = http("POST", f"{URL}/realms/{REALM}/protocol/openid-connect/token", bearer, form=form)
    return status, reply


def login(username, password, client="docs-app", scope="openid", pkce=True, bad_verifier=False):
    """Authorization code flow. Returns the token response, or the error the server gave."""
    # Keycloak marks its login cookies Secure; allow them over plain HTTP on the local test server only.
    policy = http_cookies.DefaultCookiePolicy(secure_protocols=("https", "http"))
    browser = opener(urllib.request.HTTPCookieProcessor(http_cookies.CookieJar(policy)), NoRedirect())
    verifier = secrets.token_urlsafe(48)
    query = {"client_id": client, "redirect_uri": REDIRECT, "response_type": "code", "scope": scope}
    if pkce:
        digest = hashlib.sha256(verifier.encode()).digest()
        query["code_challenge"] = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
        query["code_challenge_method"] = "S256"
    status, page, head = http("GET", f"{URL}/realms/{REALM}/protocol/openid-connect/auth?"
                              + urllib.parse.urlencode(query), via=browser)
    if status == 302:                                    # refused before any login page
        return status, urllib.parse.parse_qs(urllib.parse.urlparse(head["Location"]).query)
    action = re.search(r'action="([^"]+)"', page).group(1).replace("&amp;", "&")
    status, page, head = http("POST", action, form={"username": username, "password": password}, via=browser)
    assert status == 302, (status, page)
    code = urllib.parse.parse_qs(urllib.parse.urlparse(head["Location"]).query)["code"][0]
    form = {"grant_type": "authorization_code", "client_id": client, "code": code, "redirect_uri": REDIRECT}
    if pkce:
        form["code_verifier"] = secrets.token_urlsafe(48) if bad_verifier else verifier
    return token_endpoint(form)


def build_realm(passwords):
    """The realm the lessons describe: three users, one composite role, one group, one application."""
    admin("POST", "", {"realm": REALM, "enabled": True})
    for name in ("viewer", "editor"):
        admin("POST", f"/{REALM}/roles", {"name": name})
    viewer = admin("GET", f"/{REALM}/roles/viewer")
    admin("POST", f"/{REALM}/roles/editor/composites", [viewer])
    editor = admin("GET", f"/{REALM}/roles/editor")
    admin("POST", f"/{REALM}/groups", {"name": "finance"})
    group = admin("GET", f"/{REALM}/groups")[0]["id"]
    admin("POST", f"/{REALM}/clients", {"clientId": "docs-app", "publicClient": True,
                                        "redirectUris": [REDIRECT]})
    users = {}
    for name, role, department in (("priya", editor, "finance"), ("sam", viewer, "support"), ("lee", editor, None)):
        admin("POST", f"/{REALM}/users", {
            "username": name, "enabled": True, "emailVerified": True, "email": name + "@example.com",
            "firstName": name, "lastName": "Test",
            "credentials": [{"type": "password", "value": passwords[name], "temporary": False}]})
        users[name] = {"id": admin("GET", f"/{REALM}/users?exact=true&username={name}")[0]["id"],
                       "department": department, "password": passwords[name]}
        admin("POST", f"/{REALM}/users/{users[name]['id']}/role-mappings/realm", [role])
    admin("PUT", f"/{REALM}/users/{users['priya']['id']}/groups/{group}")
    return users


def client_id(name):
    return admin("GET", f"/{REALM}/clients?clientId={name}")[0]["id"]


def add_mapper(client, name, kind, config):
    admin("POST", f"/{REALM}/clients/{client_id(client)}/protocol-mappers/models",
          {"name": name, "protocol": "openid-connect", "protocolMapper": kind,
           "config": {"access.token.claim": "true", **config}})


def update_user(user, **changes):
    path = f"/{REALM}/users/{user['id']}"
    representation = admin("GET", path)
    representation.update(changes)
    admin("PUT", path, representation)


def update_client(name, **changes):
    path = f"/{REALM}/clients/{client_id(name)}"
    representation = admin("GET", path)
    representation.update(changes)
    admin("PUT", path, representation)


def signed_in(users, name, **kwargs):
    status, reply = login(name, users[name]["password"], **kwargs)
    assert status == 200, (name, status, reply)
    return reply


def access(users, name, **kwargs):
    return signed_in(users, name, **kwargs)["access_token"]


def check_login_and_tokens(users):
    """Lessons 2 and 6: defaults, PKCE, what a token carries."""
    status, discovery, _ = http("GET", f"{URL}/realms/{REALM}/.well-known/openid-configuration")
    assert status == 200 and {"S256", "plain"} <= set(discovery["code_challenge_methods_supported"])
    client = admin("GET", f"/{REALM}/clients?clientId=docs-app")[0]
    assert client["fullScopeAllowed"] is True                     # default for a new client
    assert login("priya", users["priya"]["password"], pkce=False)[0] == 200   # PKCE not required by default
    status, reply = login("priya", users["priya"]["password"], bad_verifier=True)
    assert status == 400 and reply["error"] == "invalid_grant"
    update_client("docs-app", attributes={**client["attributes"], "pkce.code.challenge.method": "S256"})
    refused = login("priya", users["priya"]["password"], pkce=False)
    assert refused[0] == 302 and refused[1]["error"] == ["invalid_request"], refused

    reply = signed_in(users, "priya")
    head = reply["access_token"].split(".")[0]
    header = json.loads(base64.urlsafe_b64decode(head + "=" * (-len(head) % 4)))
    assert (header["alg"], header["typ"]) == ("RS256", "JWT"), header           # not "at+jwt"
    assert (reply["expires_in"], reply["refresh_expires_in"]) == (300, 1800)
    token = claims(reply["access_token"])
    assert token["exp"] - token["iat"] == 300
    assert token["azp"] == "docs-app" and token["aud"] == "account"          # no API of ours in aud
    assert token["iss"] == f"{URL}/realms/{REALM}" and token["sub"] == users["priya"]["id"]
    assert token["scope"].split()[0] == "openid" and set(token["scope"].split()) == {"openid", "profile", "email"}
    defaults = {f"default-roles-{REALM}", "offline_access", "uma_authorization"}
    assert set(token["realm_access"]["roles"]) == defaults | {"editor", "viewer"}     # composite expanded
    included = admin("GET", f"/{REALM}/roles/default-roles-{REALM}/composites")
    assert {"offline_access", "uma_authorization"} <= {r["name"] for r in included}
    direct = {r["name"] for r in admin("GET", f"/{REALM}/users/{users['priya']['id']}/role-mappings/realm")}
    assert "editor" in direct and "viewer" not in direct
    assert set(claims(access(users, "sam"))["realm_access"]["roles"]) == defaults | {"viewer"}
    assert "groups" not in token and "department" not in token


def check_claims(users):
    """Lesson 6: groups and custom attributes reach a token only when you configure it."""
    add_mapper("docs-app", "groups", "oidc-group-membership-mapper", {"claim.name": "groups", "full.path": "false"})
    add_mapper("docs-app", "department", "oidc-usermodel-attribute-mapper",
               {"user.attribute": "department", "claim.name": "department", "jsonType.label": "String"})

    def set_departments():
        for user in users.values():
            if user["department"]:
                update_user(user, attributes={"department": [user["department"]]})

    set_departments()                                    # the server accepts the call and drops the value
    assert not admin("GET", f"/{REALM}/users/{users['priya']['id']}").get("attributes")
    assert "department" not in claims(access(users, "priya"))
    profile = admin("GET", f"/{REALM}/users/profile")
    profile["attributes"].append({"name": "department",
                                  "permissions": {"view": ["admin", "user"], "edit": ["admin"]}})
    admin("PUT", f"/{REALM}/users/profile", profile)
    set_departments()
    priya, sam, lee = (claims(access(users, n)) for n in ("priya", "sam", "lee"))
    assert priya["groups"] == ["finance"] and "groups" not in sam
    assert (priya["department"], sam["department"]) == ("finance", "support") and "department" not in lee


def decide(token, permission):
    """Ask Keycloak's token endpoint for a yes or no. Anything but a clear yes is a no."""
    status, reply = token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:uma-ticket",
                                    "audience": "docs-api", "permission": permission,
                                    "response_mode": "decision"}, token)
    return status == 200 and reply == {"result": True}


def table(token_for, permissions=("report#view", "report#edit", "handbook#edit", "report#delete")):
    """One row per user, one Y or N per permission."""
    return {n: "".join("Y" if decide(token_for(n), p) else "N" for p in permissions)
            for n in ("priya", "sam", "lee")}


def check_authorization_services(users):
    """Lesson 7: policy types, defaults, the decision table, strategies and the permission token."""
    admin("POST", f"/{REALM}/clients", {"clientId": "docs-api", "publicClient": False,
                                        "secret": secrets.token_urlsafe(24), "serviceAccountsEnabled": True,
                                        "authorizationServicesEnabled": True})
    server = f"/{REALM}/clients/{client_id('docs-api')}/authz/resource-server"
    settings = admin("GET", server)
    assert (settings["policyEnforcementMode"], settings["decisionStrategy"]) == ("ENFORCING", "UNANIMOUS")
    types = {p["type"] for p in admin("GET", server + "/policy/providers")}
    assert types == {"role", "group", "user", "client", "client-scope", "time", "regex", "aggregate",
                     "resource", "scope"}, types                  # no script ("js") type by default

    scopes = ("view", "edit", "delete")
    for name in scopes:
        admin("POST", server + "/scope", {"name": name})
    for name in ("report", "handbook"):
        admin("POST", server + "/resource", {"name": name, "scopes": [{"name": s} for s in scopes]})
    for role in ("viewer", "editor"):
        role_id = admin("GET", f"/{REALM}/roles/{role}")["id"]
        admin("POST", server + "/policy/role", {"name": "is-" + role, "roles": [{"id": role_id}]})
    group = admin("GET", f"/{REALM}/groups")[0]["id"]
    admin("POST", server + "/policy/group", {"name": "in-finance", "groups": [{"id": group}],
                                             "groupsClaim": "groups"})

    def permission(name, resources, scope, policies, **extra):
        admin("POST", server + "/permission/scope",
              {"name": name, "resources": resources, "scopes": [scope], "policies": policies, **extra})

    permission("view-any", [], "view", ["is-viewer"])
    permission("edit-handbook", ["handbook"], "edit", ["is-editor"])
    permission("edit-report", ["report"], "edit", ["is-editor", "in-finance"])

    def own(name):
        return access(users, name)

    # Columns: report#view, report#edit, handbook#edit, report#delete
    assert table(own) == {"priya": "YYYN", "sam": "YNNN", "lee": "YNYN"}

    status, reply = token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:uma-ticket",
                                    "audience": "docs-api", "permission": "report#edit",
                                    "response_include_resource_name": "true"}, own("priya"))
    assert status == 200, reply
    granted = claims(reply["access_token"])["authorization"]["permissions"]
    assert [(p["rsname"], p["scopes"]) for p in granted] == [("report", ["edit"])], granted

    old = [p for p in admin("GET", server + "/permission") if p["name"] == "edit-report"][0]["id"]
    admin("DELETE", f"{server}/permission/scope/{old}")
    permission("edit-report", ["report"], "edit", ["is-editor", "in-finance"], decisionStrategy="AFFIRMATIVE")
    assert table(own) == {"priya": "YYYN", "sam": "YNNN", "lee": "YYYN"}

    admin("POST", server + "/policy/regex", {"name": "dept-finance", "targetClaim": "department",
                                             "pattern": "^finance$"})
    permission("delete-report", ["report"], "delete", ["dept-finance"])
    assert table(own) == {"priya": "YYYY", "sam": "YNNN", "lee": "YYYN"}   # lee has no claim: refused


def check_agents(users):
    """Lesson 8: standard token exchange, what it narrows and what it does not."""
    secret = secrets.token_urlsafe(24)
    admin("POST", f"/{REALM}/clients", {"clientId": "ai-agent", "publicClient": False, "secret": secret,
                                        "attributes": {"standard.token.exchange.enabled": "true"}})
    add_mapper("ai-agent", "to-api", "oidc-audience-mapper", {"included.client.audience": "docs-api"})

    def exchange(subject, **extra):
        return token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
                               "client_id": "ai-agent", "client_secret": secret, "subject_token": subject,
                               "subject_token_type": "urn:ietf:params:oauth:token-type:access_token", **extra})

    def exchanged(subject, **extra):
        status, reply = exchange(subject, **extra)
        assert status == 200, reply
        assert "refresh_token" not in reply
        return reply["access_token"]

    status, reply = exchange(access(users, "sam"), audience="docs-api")
    assert status == 403 and reply["error"] == "access_denied"          # agent is not in the token's aud
    add_mapper("docs-app", "to-agent", "oidc-audience-mapper", {"included.client.audience": "ai-agent"})

    subject = access(users, "sam")
    before = claims(subject)
    token = claims(exchanged(subject, audience="docs-api"))
    assert token["sub"] == before["sub"] and token["azp"] == "ai-agent" and token["aud"] == "docs-api"
    assert "act" not in token and token["exp"] <= before["exp"]
    assert set(token["realm_access"]["roles"]) == set(before["realm_access"]["roles"])      # roles not narrowed
    wider = claims(exchanged(subject, audience="docs-api", scope="openid phone address"))
    assert {"phone", "address"} <= set(wider["scope"].split()) 
    assert not {"phone", "address"} & set(before["scope"].split())     # the original token had neither

    def via_agent(name):
        return exchanged(access(users, name), audience="docs-api")

    assert table(via_agent, ("report#view", "report#edit")) == {"priya": "YY", "sam": "YN", "lee": "YY"}

    update_client("ai-agent", fullScopeAllowed=False)
    narrowed = claims(via_agent("priya"))
    assert "realm_access" not in narrowed and "groups" not in narrowed
    # Role policies now see no roles. The group policy falls back to Priya's real membership
    # (edit-report is affirmative here, so the group alone is enough).
    assert table(via_agent, ("report#view", "report#edit")) == {"priya": "NY", "sam": "NN", "lee": "NN"}
    update_client("ai-agent", fullScopeAllowed=True)

    admin("PUT", f"/{REALM}/client-policies/profiles", {"profiles": [{"name": "downscope-only", "executors": [
        {"executor": "downscope-assertion-grant-enforcer", "configuration": {}}]}]})
    admin("PUT", f"/{REALM}/client-policies/policies", {"policies": [{
        "name": "agent-downscope", "enabled": True, "profiles": ["downscope-only"],
        "conditions": [{"condition": "client-access-type", "configuration": {"type": ["confidential"]}}]}]})
    status, reply = exchange(access(users, "sam"), audience="docs-api", scope="openid phone address")
    assert status == 400 and reply["error"] == "invalid_scope", reply
    admin("PUT", f"/{REALM}/client-policies/policies", {"policies": []})


def check_removal(users):
    """Lessons 2 and 8: what stops, and what a service can see, once an account is disabled."""
    secret = secrets.token_urlsafe(24)
    admin("POST", f"/{REALM}/clients", {"clientId": "checker", "publicClient": False, "secret": secret})

    def introspect(token):
        status, reply, _ = http("POST", f"{URL}/realms/{REALM}/protocol/openid-connect/token/introspect",
                                form={"client_id": "checker", "client_secret": secret, "token": token})
        assert status == 200, reply
        return reply["active"]

    add_mapper("docs-app", "to-checker", "oidc-audience-mapper", {"included.client.audience": "checker"})
    session = signed_in(users, "sam")
    agent_secret = admin("GET", f"/{REALM}/clients/{client_id('ai-agent')}/client-secret")["value"]

    def exchange_status():
        return token_endpoint({"grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
                               "client_id": "ai-agent", "client_secret": agent_secret,
                               "subject_token": session["access_token"],
                               "subject_token_type": "urn:ietf:params:oauth:token-type:access_token"})[0]

    assert exchange_status() == 200
    assert introspect(session["access_token"]) is True
    assert decide(session["access_token"], "report#view")
    update_user(users["sam"], enabled=False)
    status, reply = token_endpoint({"grant_type": "refresh_token", "client_id": "docs-app",
                                    "refresh_token": session["refresh_token"]})
    assert status == 400 and reply["error"] == "invalid_grant", reply
    assert exchange_status() == 400                      # no new token for the agent either
    assert introspect(session["access_token"]) is False
    assert not decide(session["access_token"], "report#view")
    assert claims(session["access_token"])["exp"] - claims(session["access_token"])["iat"] == 300


def server_version():
    """The running version, or a SKIP reason."""
    host = urllib.parse.urlparse(URL).hostname
    if host not in ("localhost", "127.0.0.1", "::1"):
        return None, "this script only runs against a server on your own machine"
    if not PASSWORD:
        return None, "set KEYCLOAK_ADMIN_PASSWORD to run against a local Keycloak " + VERSION
    try:
        status, reply, _ = http("GET", URL + "/admin/serverinfo", admin_token())
    except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
        return None, f"no server at {URL} ({error})"
    found = reply["systemInfo"]["version"]
    if found != VERSION:
        return None, f"found Keycloak {found}, need {VERSION}"
    return found, None


def main():
    version, reason = server_version()
    if reason:
        print("SKIP  Keycloak:", reason)
        return
    passwords = {name: secrets.token_urlsafe(16) for name in ("priya", "sam", "lee")}
    try:
        users = build_realm(passwords)
        for check in (check_login_and_tokens, check_claims, check_authorization_services,
                      check_agents, check_removal):
            check(users)
            print(f"PASS  Keycloak {version}: {check.__name__}")
    finally:
        admin("DELETE", "/" + REALM)


if __name__ == "__main__":
    sys.exit(main())
