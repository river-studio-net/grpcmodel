from grpcmodel import Field, GRPCModel


class SearchRequest(GRPCModel):
    query = Field("")
    page_number = Field(0)
    results_per_page = Field(0)
