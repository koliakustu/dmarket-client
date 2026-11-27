from decimal import Decimal, ROUND_HALF_UP
from typing import Annotated
from pydantic import AliasPath, BaseModel, BeforeValidator, Field

def _parse_dollars_to_cents(v: str | int | float | Decimal) -> int:
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    return int((Decimal(str(v)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def _none_to_list(v: list | None) -> list:
    return [] if v is None else v

DollarStrToCents = Annotated[int, BeforeValidator(_parse_dollars_to_cents)]

class OfferItem(BaseModel):
    created_at: str = Field(alias="createdAt")
    offer_id: str = Field(alias="offerId")
    price: int = Field(alias="priceCents")
    locked: bool
    title: str = Field(validation_alias=AliasPath("attributes", "title"))
    category_path: str = Field(validation_alias=AliasPath("attributes", "categoryPath"))
    tradable: bool = Field(validation_alias=AliasPath("attributes", "tradable"))

class BuyOrder(BaseModel):
    amount: int
    price: int
    title: str

class ItemSale(BaseModel):
    price: DollarStrToCents
    date: int
    operation_type: str = Field(alias="txOperationType")

class BalanceResponse(BaseModel):
    dmc: str
    usd: str
    dmc_available_to_withdraw: str = Field(alias="dmcAvailableToWithdraw")
    usd_available_to_withdraw: str = Field(alias="usdAvailableToWithdraw")

class UserProfileResponse(BaseModel):
    email: str
    id: str

class MarketplaceOffersResponse(BaseModel):
    items: Annotated[list[OfferItem], BeforeValidator(_none_to_list)] = Field(default_factory=list)
    total: int = 0
    cursor: str | None = None

class TargetsByTitleResponse(BaseModel):
    orders: Annotated[list[BuyOrder], BeforeValidator(_none_to_list)] = Field(default_factory=list)

class ItemSalesHistoryResponse(BaseModel):
    sales: Annotated[list[ItemSale], BeforeValidator(_none_to_list)] = Field(default_factory=list)

