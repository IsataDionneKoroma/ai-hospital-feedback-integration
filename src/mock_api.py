"""Single-process, in-memory destination for synthetic feedback only."""

import json
import os
from secrets import compare_digest

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .input_validation import _unique_object
from .output_validation import validate_output


def create_app(*, temporary_failures=0):
    key = os.getenv("DESTINATION_API_KEY", "")
    if not key.strip() or not key.isascii() or not key.isprintable() or key != key.strip():
        raise RuntimeError("Missing or invalid DESTINATION_API_KEY")
    app = FastAPI()
    records = app.state.records = {}
    app.state.failures_left = temporary_failures

    @app.post("/api/feedback")
    async def receive(request: Request):
        def reply(code, status, source_id=None):
            return JSONResponse({"status": status, "source_id": source_id}, status_code=code)

        keys = request.headers.getlist("x-api-key")
        if len(keys) != 1 or not compare_digest(keys[0].encode(), key.encode()):
            return reply(401, "unauthorized")
        if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
            return reply(400, "invalid")
        try:
            record = json.loads((await request.body()).decode(), object_pairs_hook=_unique_object)
            validate_output(record)
        except ValueError:
            return reply(400, "invalid")
        identifier = record["source_id"]
        # No await between lookup and insertion on the single event loop.
        if identifier in records:
            return reply(409, "duplicate", identifier)
        if app.state.failures_left > 0:
            app.state.failures_left -= 1
            return reply(503, "unavailable", identifier)
        records[identifier] = record
        return reply(201, "created", identifier)

    return app
