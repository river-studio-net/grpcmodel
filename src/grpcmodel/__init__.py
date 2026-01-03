"""GRPCModel - A SQLModel extension with gRPC/protobuf support."""

# Import the main GRPCModel class and related components
from .main import GRPCModel, Field, FieldInfo, GRPCModelMetaclass

# Re-export GRPCModel as SQLModel so tests can use it as a drop-in replacement
SQLModel = GRPCModel

# Re-export SQLModel components that tests use
from sqlmodel import (
    Relationship,
    Session,
    create_engine,
    select,
)

# Re-export SQLModel internals that tests use
from sqlmodel.main import default_registry

# Re-export SQLModel default utilities
from sqlmodel.default import Default

# Re-export SQLModel pool utilities
from sqlmodel.pool import StaticPool

# Re-export SQLAlchemy components that tests use
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    String,
    create_mock_engine,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import RelationshipProperty, relationship
from sqlalchemy.sql.type_api import TypeEngine

__all__ = [
    # Main classes
    "GRPCModel",
    "SQLModel",  # Alias for GRPCModel
    "Field",
    "FieldInfo",
    "GRPCModelMetaclass",
    # SQLModel components
    "Relationship",
    "Session",
    "create_engine",
    "select",
    "default_registry",
    "Default",
    "StaticPool",
    # SQLAlchemy components
    "Column",
    "ForeignKey",
    "Integer",
    "String",
    "create_mock_engine",
    "IntegrityError",
    "RelationshipProperty",
    "relationship",
    "TypeEngine",
]

