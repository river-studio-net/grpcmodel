# package nested

from grpcmodel import Field, GRPCModel
import core



class Container(GRPCModel):
    item: "Container.Item" | None = Field(default=None, description="")
    wrappers: list["Container.Wrapper"] = Field(default_factory=list, description="")
    class Item(GRPCModel):
        user: core.User | None = Field(default=None, description="")
        status: core.Status | None = Field(default=core.Status.STATUS_UNSPECIFIED, description="")
    class Wrapper(GRPCModel):
        item: "Container.Item" | None = Field(default=None, description="")
        note: str | None = Field(default='', description="")
