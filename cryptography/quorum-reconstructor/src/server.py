import asyncio
import json
import random
import time
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

FLAG_PATH = "flag.txt"


def read_flag():
    with open(FLAG_PATH, "r") as f:
        return f.read().strip()


# GF(P) arithmetic for a degree-2 (3-point threshold) secret sharing scheme.
# P is a 61-bit Mersenne prime -- brute-forcing the secret directly is infeasible.
P = 2305843009213693951
DEGREE = 2
POINTS_NEEDED = DEGREE + 1

MAX_SHARES_PER_EPOCH = 2  # self-imposed: this node alone must never reach quorum
ROTATE_SECONDS = 6.0
ISSUE_DELAY = 0.25  # simulated cross-node consensus log append latency


def eval_poly(coeffs, x):
    result = 0
    for power, c in enumerate(coeffs):
        result = (result + c * pow(x, power, P)) % P
    return result


def lagrange_at_zero(points):
    secret = 0
    for i, (xi, yi) in enumerate(points):
        num, den = 1, 1
        for j, (xj, _) in enumerate(points):
            if i == j:
                continue
            num = (num * (-xj)) % P
            den = (den * (xi - xj)) % P
        secret = (secret + yi * num * pow(den, P - 2, P)) % P
    return secret % P


@dataclass
class Epoch:
    id: int
    coeffs: Tuple[int, int, int]
    shares: Dict[int, int] = field(default_factory=dict)
    issued_count: int = 0


def new_epoch(epoch_id: int) -> Epoch:
    coeffs = tuple(random.randint(1, P - 1) for _ in range(DEGREE + 1))
    return Epoch(id=epoch_id, coeffs=coeffs)


CURRENT_EPOCH = new_epoch(1)
PREVIOUS_EPOCH: Optional[Epoch] = None
EPOCH_STARTED_AT = time.time()

app = FastAPI()


async def epoch_rotator():
    global CURRENT_EPOCH, PREVIOUS_EPOCH, EPOCH_STARTED_AT
    while True:
        await asyncio.sleep(ROTATE_SECONDS)
        PREVIOUS_EPOCH = CURRENT_EPOCH
        CURRENT_EPOCH = new_epoch(CURRENT_EPOCH.id + 1)
        EPOCH_STARTED_AT = time.time()


@app.on_event("startup")
async def startup():
    asyncio.create_task(epoch_rotator())


async def issue_share(epoch: Epoch):
    if epoch.issued_count >= MAX_SHARES_PER_EPOCH:
        return None
    # Simulated latency while this issuance is appended to the cluster's
    # shared consensus log before being committed.
    await asyncio.sleep(ISSUE_DELAY)
    epoch.issued_count += 1
    x = random.randint(1, P - 1)
    while x in epoch.shares:
        x = random.randint(1, P - 1)
    y = eval_poly(epoch.coeffs, x)
    epoch.shares[x] = y
    return (x, y)


def find_epoch(epoch_id: int) -> Optional[Epoch]:
    if CURRENT_EPOCH.id == epoch_id:
        return CURRENT_EPOCH
    if PREVIOUS_EPOCH is not None and PREVIOUS_EPOCH.id == epoch_id:
        return PREVIOUS_EPOCH
    return None


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    epoch = CURRENT_EPOCH
    rotate_in = max(0.0, ROTATE_SECONDS - (time.time() - EPOCH_STARTED_AT))

    result = await issue_share(epoch)
    if result is None:
        await websocket.send_json({
            "type": "quota_exceeded",
            "epoch_id": epoch.id,
            "message": (
                f"Epoch {epoch.id} issuance cap reached "
                f"({MAX_SHARES_PER_EPOCH}/{MAX_SHARES_PER_EPOCH}). Quorum "
                f"reconstruction requires {POINTS_NEEDED} independently-held "
                "shares; this node will not unilaterally exceed its own "
                "per-epoch issuance cap. Wait for the next epoch."
            )
        })
    else:
        x, y = result
        await websocket.send_json({
            "type": "share",
            "epoch_id": epoch.id,
            # x/y/p exceed Number.MAX_SAFE_INTEGER -- sent as strings so JS
            # clients don't silently lose precision via JSON number parsing.
            "x": str(x),
            "y": str(y),
            "p": str(P),
            "degree": DEGREE,
            "points_needed": POINTS_NEEDED,
            "rotate_in": round(rotate_in, 3)
        })

    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "message": "Invalid JSON."})
                continue

            if msg.get("type") != "reconstruct":
                await websocket.send_json({"type": "error", "message": "Unknown message type."})
                continue

            try:
                target_id = int(msg.get("epoch_id", -1))
            except (TypeError, ValueError):
                await websocket.send_json({"type": "error", "message": "Invalid epoch_id."})
                continue

            target = find_epoch(target_id)
            points = msg.get("points", [])

            if target is None:
                await websocket.send_json({"type": "error", "message": "Unknown or expired epoch."})
                continue

            if not isinstance(points, list) or len(points) != POINTS_NEEDED:
                await websocket.send_json({"type": "error", "message": f"Need exactly {POINTS_NEEDED} points."})
                continue

            try:
                points = [(int(px), int(py)) for px, py in points]
            except (TypeError, ValueError):
                await websocket.send_json({"type": "error", "message": "Malformed points."})
                continue

            xs = [px for px, _ in points]
            if len(set(xs)) != len(xs):
                await websocket.send_json({"type": "error", "message": "Points must have distinct x-values."})
                continue

            if any(target.shares.get(px) != py for px, py in points):
                await websocket.send_json({"type": "error", "message": "One or more points were never issued for this epoch."})
                continue

            secret = lagrange_at_zero(points)
            if secret == target.coeffs[0]:
                await websocket.send_json({
                    "type": "success",
                    "message": f"QUORUM RECONSTRUCTED. STATE DUMP: {read_flag()}"
                })
            else:
                await websocket.send_json({"type": "error", "message": "Reconstruction mismatch."})

    except WebSocketDisconnect:
        pass


app.mount("/", StaticFiles(directory="static", html=True), name="static")
