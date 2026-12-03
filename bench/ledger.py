"""Minimal JSON Ledger API v2 client for cost measurement (stdlib only)."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass, field

PKG = "#cost-patterns"
USER = "bench"


class LedgerError(RuntimeError):
    pass


def _req(url: str, body=None, raw: bytes | None = None, ctype="application/json", timeout=60):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    if data is not None:
        req.add_header("Content-Type", ctype)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            txt = r.read().decode()
            return json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        raise LedgerError(f"{url} -> {e.code}: {e.read().decode()[:2000]}") from None


def tid(module_entity: str) -> str:
    return f"{PKG}:{module_entity}"


def create(template: str, args: dict) -> dict:
    return {"CreateCommand": {"templateId": tid(template), "createArguments": args}}


def exercise(template: str, cid: str, choice: str, arg: dict | None = None) -> dict:
    return {"ExerciseCommand": {"templateId": tid(template), "contractId": cid,
                                "choice": choice, "choiceArgument": arg or {}}}


@dataclass
class Measurement:
    label: str
    est_request: int | None = None
    est_response: int | None = None
    est_total: int | None = None
    prepared_tx_bytes: int | None = None
    paid_request: int | None = None
    update_id: str | None = None
    created: list = field(default_factory=list)  # [(templateId, contractId)]

    def row(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "created"}


class Participant:
    def __init__(self, name: str, port: int):
        self.name, self.base = name, f"http://localhost:{port}"
        self.sync_id: str | None = None

    def post(self, path, body=None, **kw):
        return _req(self.base + path, body, **kw)

    def get(self, path):
        return _req(self.base + path)

    def upload_dar(self, path: str):
        with open(path, "rb") as f:
            self.post("/v2/packages", raw=f.read(), ctype="application/octet-stream")

    def allocate(self, hint: str) -> str:
        r = self.post("/v2/parties", {"partyIdHint": f"{hint}-{uuid.uuid4().hex[:6]}", "identityProviderId": ""})
        return r["partyDetails"]["party"]

    def synchronizer(self) -> str:
        if not self.sync_id:
            r = self.get("/v2/state/connected-synchronizers")
            self.sync_id = r["connectedSynchronizers"][0]["synchronizerId"]
        return self.sync_id

    def prepare(self, cmds: list, act_as: list[str], read_as: list[str] | None = None) -> dict:
        return self.post("/v2/interactive-submission/prepare", {
            "userId": USER, "commandId": uuid.uuid4().hex, "commands": cmds,
            "actAs": act_as, "readAs": read_as or [], "synchronizerId": self.synchronizer(),
            "packageIdSelectionPreference": [], "verboseHashing": False,
            "estimateTrafficCost": {"disabled": False, "expectedSignatures": []},
        })

    def submit(self, cmds: list, act_as: list[str], read_as: list[str] | None = None):
        cmd_id = uuid.uuid4().hex
        r = self.post("/v2/commands/submit-and-wait-for-transaction", {
            "commands": {"commands": cmds, "commandId": cmd_id, "userId": USER,
                         "actAs": act_as, "readAs": read_as or [],
                         "synchronizerId": self.synchronizer()},
            "transactionFormat": {
                "eventFormat": {"filtersByParty": {p: {"cumulative": [{"identifierFilter": {"WildcardFilter": {"value": {"includeCreatedEventBlob": False}}}}]} for p in act_as},
                                "verbose": False},
                "transactionShape": "TRANSACTION_SHAPE_ACS_DELTA"},
        })
        return cmd_id, r["transaction"]

    def completion(self, cmd_id: str, act_as: list[str], begin_exclusive: int) -> dict:
        r = self.post(f"/v2/commands/completions?limit=50&stream_idle_timeout_ms=1500",
                      {"userId": USER, "parties": act_as, "beginExclusive": begin_exclusive})
        for item in r:
            c = item.get("completionResponse", {}).get("Completion", {}).get("value")
            if c and c.get("commandId") == cmd_id:
                return c
        raise LedgerError(f"completion for {cmd_id} not found in {json.dumps(r)[:500]}")

    def run(self, label: str, cmds: list, act_as: list[str], estimate=True) -> Measurement:
        """Prepare (for the cost estimate) then actually submit (for the paid cost)."""
        m = Measurement(label)
        if estimate:
            p = self.prepare(cmds, act_as)
            ce = p.get("costEstimation") or {}
            m.est_request = int(ce.get("confirmationRequestTrafficCostEstimation", 0))
            m.est_response = int(ce.get("confirmationResponseTrafficCostEstimation", 0))
            m.est_total = int(ce.get("totalTrafficCostEstimation", 0))
            m.prepared_tx_bytes = len(p["preparedTransaction"]) * 3 // 4  # base64 -> bytes
        cmd_id, tx = self.submit(cmds, act_as)
        m.update_id = tx["updateId"]
        off = int(tx["offset"])
        comp = self.completion(cmd_id, act_as, off - 1)
        m.paid_request = int(comp.get("paidTrafficCost", 0))
        for ev in tx.get("events", []):
            ce = ev.get("CreatedEvent")
            if ce:
                m.created.append((ce["templateId"], ce["contractId"]))
        return m


def find(m: Measurement, entity: str) -> str:
    """Contract id of the first created contract whose template ends with ':<entity>'."""
    for t, c in m.created:
        if t.endswith(":" + entity):
            return c
    raise KeyError(f"{entity} not created in {m.label}: {m.created}")
