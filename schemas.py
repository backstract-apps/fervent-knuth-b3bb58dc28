from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Bookings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    move_id: Optional[Union[int, float]]=None
    move_date_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBookings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    move_id: Optional[Union[int, float]]=None
    move_date_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BundleItems(BaseModel):
    bundle_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBundleItems(BaseModel):
    bundle_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    amount: float
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    amount: float
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Providers(BaseModel):
    name: str
    category_id: Optional[Union[int, float]]=None
    rating: Optional[float]=None
    contact_email: Optional[str]=None
    phone_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProviders(BaseModel):
    name: str
    category_id: Optional[Union[int, float]]=None
    rating: Optional[float]=None
    contact_email: Optional[str]=None
    phone_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    booking_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    booking_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceBundles(BaseModel):
    bundle_name: str
    description: Optional[str]=None
    price: float
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadServiceBundles(BaseModel):
    bundle_name: str
    description: Optional[str]=None
    price: float
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceCategories(BaseModel):
    category_name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadServiceCategories(BaseModel):
    category_name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserMoves(BaseModel):
    user_id: Optional[Union[int, float]]=None
    origin_address: str
    destination_address: str
    target_move_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserMoves(BaseModel):
    user_id: Optional[Union[int, float]]=None
    origin_address: str
    destination_address: str
    target_move_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostBundleItems(BaseModel):
    bundle_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBundleItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    bundle_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    move_id: Optional[Union[int, float]]=None
    move_date_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    move_id: Optional[Union[int, float]]=None
    move_date_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    payment_method: Optional[str]=None
    transaction_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    booking_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    provider_id: Optional[Union[int, float]]=None
    booking_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserMoves(BaseModel):
    user_id: Optional[Union[int, float]]=None
    origin_address: str = Field(..., max_length=100)
    destination_address: str = Field(..., max_length=100)
    target_move_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProviders(BaseModel):
    name: str = Field(..., max_length=255)
    category_id: Optional[Union[int, float]]=None
    rating: Optional[Any]=None
    contact_email: Optional[str]=None
    phone_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProvidersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    category_id: Optional[Union[int, float]]=None
    rating: Optional[Any]=None
    contact_email: Optional[str]=None
    phone_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceBundles(BaseModel):
    bundle_name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceBundlesId(BaseModel):
    id: str = Field(..., max_length=100)
    bundle_name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceCategories(BaseModel):
    category_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    category_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserMovesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    origin_address: str = Field(..., max_length=100)
    destination_address: str = Field(..., max_length=100)
    target_move_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetBundleItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_bundle_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBundleItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bundle_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserMovesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_moves_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProvidersIdQueryParams(BaseModel):
    """Query parameter validation for get_providers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProvidersIdQueryParams(BaseModel):
    """Query parameter validation for delete_providers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceBundlesIdQueryParams(BaseModel):
    """Query parameter validation for get_service_bundles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_service_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserMovesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_moves_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceBundlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_bundles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
