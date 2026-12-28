# OAuth 2.0, OpenID Connect and tokens

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Someone leaves the company at ten o'clock, and IT disables her account a minute later. At four minutes past, one of your APIs is still answering her laptop, and the security lead wants to know why. The answer is usually sitting in a token that was issued before anybody knew she was leaving, so it helps to know what a token is and who checks it.

## Delegation first, then login

**OAuth 2.0** lets one application reach another on a user's behalf without ever holding the user's password. A calendar app can read your contacts because you told the contacts service that it may. **OpenID Connect** (OIDC) is a layer on top of OAuth that adds login, so the app also learns who you are.

```mermaid
flowchart LR
  U["User"] -->|"1. logs in and consents"| AS["Authorization server<br/>(identity provider)"]
  C["Client app"] -->|"2. asks for tokens"| AS
  AS -->|"3. ID token + access token"| C
  C -->|"4. calls with access token"| RS["Resource server<br/>(your API)"]
  RS -->|"5. validates the token,<br/>then decides"| C
```

The OAuth specification, RFC 6749, names four roles. The **resource owner** is whoever can grant access, usually the user. The **client** is the app that wants to act for her. The **authorization server** authenticates her and issues tokens, and the **resource server** is the API that holds the data. When the authorization server also handles login, you'll hear it called the identity provider.

## Three tokens with three readers

| Token | What it says | Who it's for |
| --- | --- | --- |
| **ID token** | This person logged in, and here are some facts about that | The client app |
| **Access token** | The holder may call an API within these limits | The resource server |
| **Refresh token** | The holder may ask for a new access token | The authorization server |

The mistake to watch for is an API that accepts an ID token as proof of access. OpenID Connect requires the client's own id in the ID token's audience, because the token is addressed to the app. A refresh token is never sent to your APIs, and it's worth protecting hard because it can produce new access tokens.

## The login flow to ask for

Ask for the **authorization code flow with PKCE** (Proof Key for Code Exchange). The app makes up a random secret, sends a hash of it when login starts, and shows the secret itself when it swaps the returned code for tokens. Somebody who steals the code on the way doesn't have the secret, so the code is useless to them.

The IETF's security best practice for OAuth, RFC 9700 (January 2025), says public clients, meaning apps that can't keep a secret, MUST use PKCE. For server-side clients it says PKCE is RECOMMENDED. It also says clients SHOULD NOT use the older implicit grant, which hands tokens back in the browser's redirect, and that the password grant, where your app collects the password itself, MUST NOT be used.

Browser apps deserve their own question. RFC 10017, published in August 2026, strongly recommends a **backend for frontend** for business applications, sensitive applications and applications that handle personal data. In that design your own server holds the tokens and the browser gets only a cookie. It costs you a server component to build and run. In return, a hostile script in the page has no tokens to carry away, although it can still send requests while the user's tab is open.

## Scope, role and claim

These three get mixed up in almost every requirements meeting.

| Term | What it describes | Example |
| --- | --- | --- |
| **Scope** | What this client asked to do, and was granted | `read:invoices` |
| **Role** | What this user is allowed to do | `editor` |
| **Claim** | Any fact carried inside a token | `"department": "finance"` |

A good API asks two questions before it acts. May this user do this, and was this client allowed to do it for her? A role alone would let any app she signs into use everything she has.

## What a token looks like

The shape below comes from a local Keycloak 26.8.4 server, using the script described further down. The ids and timestamps here are made up, and the other values are ones the script asserts.

```json
{
  "iss": "http://127.0.0.1:8180/realms/demo",
  "sub": "3f0b0c1e-0000-4000-8000-000000000001",
  "azp": "docs-app",
  "aud": "account",
  "scope": "openid profile email",
  "realm_access": { "roles": ["viewer", "editor", "offline_access",
                              "default-roles-demo", "uma_authorization"] },
  "iat": 1800000000,
  "exp": 1800000300
}
```

`iss` says who issued it, `sub` is the user's stable id, and `azp` is the client it was issued to. `scope` limits the client, while `realm_access` is Keycloak's own claim name for roles. The token lasts `exp` minus `iat`, which is 300 seconds, and the refresh token in the same test lasted 1,800 seconds.

Look closely at `aud`, the audience. It says `account`, which is Keycloak's built-in account client, and your API isn't mentioned. An API that checks the audience will refuse this token until you add your API to it, for example with an audience mapper. An API that doesn't check will accept it, which is the worse outcome.

Two defaults from the same test belong on your security review. A new client did not require PKCE, although the server enforced it once the client was set to require `S256`. The server's discovery document also advertised `plain` next to `S256`, and `plain` sends the secret itself at the start, which defeats much of the point. RFC 7636 says a client that can use `S256` MUST use it.

## What the API has to check

Decoding a token only reads it. A signed JSON Web Token (JWT) becomes trustworthy after the API has checked it, and RFC 9068, a standard profile for JWT access tokens, gives a good list:

1. The **signature**, with the issuer's published keys, using an algorithm you allow. `none` is always refused.
2. The **issuer** matches the one you expect exactly.
3. The **audience** includes this API.
4. The **expiry** hasn't passed, with a small allowance for clock differences.

Then comes your own decision about whether this scope and this user permit this action. RFC 9068 also expects a `typ` header of `at+jwt`, which helps an API tell an access token from an ID token. The Keycloak token in the test said `JWT`, so don't switch that check on without looking at what your server sends.

## Worked example: how long does a removed user keep access?

*This example is invented, to show the method. The times and lifetimes are assumed.*

Dana logs in at 09:58 and her account is disabled at 10:01. Assume her app asks for a new access token only when the old one expires.

| Design | Access token lifetime | Her access ends | Why |
| --- | --- | --- | --- |
| A: long-lived tokens | 8 hours | 17:58 | The API checks the signature and expiry and nothing else |
| B: short tokens | 5 minutes | 10:03 | The refresh at 10:03 is refused |
| C: B, plus a live check on payments | 5 minutes | 10:01 for payments, 10:03 for the rest | The API asks the server before each payment |

If the app had refreshed just before 10:01, design B would run to nearly 10:06, so the honest promise to a customer is "up to five minutes after we disable the account". The live check is called **introspection** (RFC 7662), where the API asks the authorization server whether a token is still active. In the Keycloak test, disabling a user made the refresh fail and made introspection answer `active: false`, while the access token itself still carried its original five-minute expiry.

## What you trade

Short lifetimes shrink the window after a removal, and they add traffic and a dependency on the authorization server being up. Introspection closes the window for one action at the price of a network call each time. Putting roles in the token saves a lookup but the answer can be stale. A crowded token also gets large and tells whoever reads it more than they needed to know.

I'd sort actions into two piles with the customer's security team: those where a few minutes of stale access is tolerable, and those where it isn't. Only the second pile needs the live check.

## Where it goes wrong

- **The ID token is used as an API credential.** It was never addressed to the API.
- **Nobody checks the audience.** A token meant for service A works on service B.
- **The token is decoded but not verified.** Anyone can write JSON.
- **Tokens sit in `localStorage`.** RFC 10017 notes that it doesn't protect against malicious JavaScript running in your page.
- **Lifetimes were picked for convenience**, and the removal promise in the contract was never compared with them.

## Run it yourself

This sketch shows the order of an API's checks. The helper functions are imaginary and it is not production code, so use a maintained library.

```python
def authenticate(request, keys, issuer, audience):
    token = bearer_token(request)                        # from the Authorization header
    claims = jwt_verify(token, keys, algorithms=["RS256"],
                        issuer=issuer, audience=audience,
                        leeway=30)                       # signature, iss, aud, exp
    return Subject(id=claims["sub"],
                   roles=claims.get("realm_access", {}).get("roles", []),
                   scopes=claims.get("scope", "").split())
```

`access-control/code/keycloak_checks.py` asserts the Keycloak behaviour in this lesson against a local 26.8.4 server. It creates a throwaway realm and deletes it afterwards. Set `KEYCLOAK_URL` and `KEYCLOAK_ADMIN_PASSWORD` for your test server, then run the file. With no server, or a different version, it prints SKIP.

## What to do next

- [ ] List every client and the login flow it uses, and ask that each one require PKCE with `S256`.
- [ ] Ask for proof that each API checks signature, issuer, audience and expiry.
- [ ] Write down the longest a disabled user can still act, in minutes.
- [ ] Choose the actions that get a live check.
- [ ] Find out where browser apps keep their tokens.

Then ask your engineering team: if we disable an account right now, which of our APIs would still accept that person's token, and until when?

## Related lessons

- [Authentication, authorization and the access-control model](./authentication-authorization-and-the-access-control-model.md): where a token fits in a decision.
- [Keycloak: realms, clients, roles, groups and tokens](./keycloak-realms-clients-roles-groups-and-tokens.md): how one server issues them.
- [Access control for AI agents](./access-control-for-ai-agents.md): passing a user's authority to an agent.
- [The request-response contract](../api-integrations/the-request-response-contract.md): the HTTP basics under tokens.

## Sources

- IETF, [RFC 6749, *The OAuth 2.0 Authorization Framework*](https://www.rfc-editor.org/rfc/rfc6749.txt), sections 1.1 and 1.5: the four roles and refresh tokens (as of 2026-12-28).
- IETF, [RFC 7636, *Proof Key for Code Exchange by OAuth Public Clients*](https://www.rfc-editor.org/rfc/rfc7636.txt), section 4: the verifier, the challenge and the `S256` requirement (as of 2026-12-28).
- IETF, [RFC 9700, *Best Current Practice for OAuth 2.0 Security*](https://www.rfc-editor.org/rfc/rfc9700.txt), January 2025, sections 2.1.1, 2.1.2 and 2.4 (as of 2026-12-28).
- IETF, [RFC 10017, *OAuth 2.0 for Browser-Based Applications*](https://www.rfc-editor.org/rfc/rfc10017.txt), August 2026, sections 6.1 and 8.5 (as of 2026-12-28).
- OpenID Foundation, [*OpenID Connect Core 1.0*](https://openid.net/specs/openid-connect-core-1_0.html), sections 2 and 3.1.3.7: the ID token and its audience (as of 2026-12-28).
- IETF, [RFC 8725, *JSON Web Token Best Current Practices*](https://www.rfc-editor.org/rfc/rfc8725.txt), section 3.1: allow only the algorithms you expect (as of 2026-12-28).
- IETF, [RFC 9068, *JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens*](https://www.rfc-editor.org/rfc/rfc9068.txt), sections 2.1 and 4 (as of 2026-12-28).
- IETF, [RFC 7662, *OAuth 2.0 Token Introspection*](https://www.rfc-editor.org/rfc/rfc7662.txt), section 2 (as of 2026-12-28).
- The Keycloak values, defaults and removal behaviour are asserted by `access-control/code/keycloak_checks.py`, run against Keycloak 26.8.4 on 2026-12-28. Dana, the times and the code sketch are invented.
