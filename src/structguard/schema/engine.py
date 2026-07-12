"""
Schema Engine
=============
Normalizes four different schema styles (Pydantic BaseModel, stdlib dataclass,
TypedDict, raw JSON Schema dict) into one internal representation so the rest
of the SDK (validator, repair, prompting) doesn't need to care which style the
developer used.
"""
from __future__ import annotations

import dataclasses
import json
import typing
from typing import Any, Type, Union

from pydantic import BaseModel, TypeAdapter, ValidationError

from ..exceptions import InvalidSchemaError


class NormalizedSchema:
    """
    Wraps any supported schema type behind a single interface:
      - .json_schema()      -> dict, for prompt injection
      - .validate(data)     -> instance (or dict for JSON Schema mode)
      - .kind                -> "pydantic" | "dataclass" | "typeddict" | "json_schema"
    """

    def __init__(self, schema: Any):
        self.original = schema
        self.kind, self._adapter, self._target = self._resolve(schema)

    # ---- resolution -------------------------------------------------

    @staticmethod
    def _resolve(schema: Any):
        # 1. Pydantic BaseModel subclass
        if isinstance(schema, type) and issubclass(schema, BaseModel):
            return "pydantic", TypeAdapter(schema), schema

        # 2. stdlib dataclass
        if dataclasses.is_dataclass(schema) and isinstance(schema, type):
            return "dataclass", TypeAdapter(schema), schema

        # 3. TypedDict (detected via __required_keys__/__annotations__ pattern)
        if isinstance(schema, type) and hasattr(schema, "__annotations__") and hasattr(schema, "__total__"):
            return "typeddict", TypeAdapter(schema), schema

        # 4. Raw JSON Schema dict
        if isinstance(schema, dict) and ("type" in schema or "properties" in schema):
            return "json_schema", None, schema

        raise InvalidSchemaError(
            "Unsupported schema type. Use a Pydantic BaseModel, a dataclass, "
            "a TypedDict, or a raw JSON Schema dict.",
            context={"schema_repr": repr(schema)[:200]},
        )

    # ---- public API ---------------------------------------------------

    def json_schema(self) -> dict:
        """Return a JSON-Schema dict describing the expected output shape."""
        if self.kind == "json_schema":
            return self._target
        return self._adapter.json_schema()

    def validate(self, data: dict) -> Any:
        """
        Validate `data` against the schema.
        Returns a Pydantic/dataclass instance for those kinds, or the raw
        dict (unchanged) for json_schema kind since there's no Python class
        to instantiate.
        Raises pydantic.ValidationError on failure (caller wraps it).
        """
        if self.kind == "json_schema":
            # Lightweight structural check via pydantic's generic validator
            TypeAdapter(dict).validate_python(data)
            self._check_json_schema(data, self._target)
            return data
        return self._adapter.validate_python(data)

    @staticmethod
    def _check_json_schema(data: dict, schema: dict) -> None:
        """Minimal required-field + type check for raw JSON Schema dicts."""
        required = schema.get("required", [])
        missing = [f for f in required if f not in data]
        if missing:
            raise ValidationError.from_exception_data(
                "JSONSchema",
                [{"type": "missing", "loc": (f,), "input": data} for f in missing],
            )

    def field_names(self) -> list[str]:
        if self.kind == "json_schema":
            return list(self._target.get("properties", {}).keys())
        return list(self.json_schema().get("properties", {}).keys())


def normalize(schema: Any) -> NormalizedSchema:
    return NormalizedSchema(schema)
