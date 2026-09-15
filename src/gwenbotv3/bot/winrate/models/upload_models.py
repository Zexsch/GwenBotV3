from pydantic import BaseModel, ConfigDict


class Image(BaseModel):
    model_config = ConfigDict(extra="ignore")
    full: str


class Item(BaseModel):
    model_config = ConfigDict(extra="ignore")
    name: str
    image: Image


class Items(BaseModel):
    model_config = ConfigDict(extra="ignore")
    data: dict[str, Item]


class Images(BaseModel):
    full: str
    link: str
