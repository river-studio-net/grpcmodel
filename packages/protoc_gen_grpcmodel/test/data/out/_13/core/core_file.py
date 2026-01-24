# package core

from enum import Enum
from grpcmodel import Field, GRPCModel



class Status(Enum):
    STATUS_UNSPECIFIED = 0
    STATUS_ACTIVE = 1
    STATUS_INACTIVE = 2


class User(GRPCModel):
    id: str | None = Field(default='', description="")
    name: str | None = Field(default='', description="")
    tags: list[str] = Field(default_factory=list, description="")
    status: "Status" | None = Field(default=Status.STATUS_UNSPECIFIED, description="")
    scores: dict[str | None, int | None] = Field(default_factory=dict, description="")


class Profile(GRPCModel):
    email: str | None = Field(default='', description="")
    phone: str | None = Field(default='', description="")
    owner: "User" | None = Field(default=None, description="")
    status: "Status" | None = Field(default=Status.STATUS_UNSPECIFIED, description="")
    oneof contact:
        email: str | None = Field(default='', description="")
        phone: str | None = Field(default='', description="")
