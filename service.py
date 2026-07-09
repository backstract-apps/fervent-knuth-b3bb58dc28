from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_bundle_items(
    request: Request,
    db: Session,
):

    query = db.query(models.BundleItems)

    bundle_items_all = query.all()
    bundle_items_all = (
        [new_data.to_dict() for new_data in bundle_items_all]
        if bundle_items_all
        else bundle_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bundle_items_all": bundle_items_all},
    }
    return res


async def get_bundle_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BundleItems)
    query = query.filter(and_(models.BundleItems.id == id))

    bundle_items_one = query.first()

    bundle_items_one = (
        (
            bundle_items_one.to_dict()
            if hasattr(bundle_items_one, "to_dict")
            else vars(bundle_items_one)
        )
        if bundle_items_one
        else bundle_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bundle_items_one": bundle_items_one},
    }
    return res


async def post_bundle_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostBundleItems,
):
    bundle_id: Union[int, float] = raw_data.bundle_id
    provider_id: Union[int, float] = raw_data.provider_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bundle_id": bundle_id,
        "provider_id": provider_id,
        "created_at_dt": created_at_dt,
    }
    new_bundle_items = models.BundleItems(**record_to_be_added)
    db.add(new_bundle_items)
    db.commit()
    db.refresh(new_bundle_items)
    bundle_items_inserted_record = new_bundle_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bundle_items_inserted_record": bundle_items_inserted_record},
    }
    return res


async def put_bundle_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBundleItemsId,
):
    id: str = raw_data.id
    bundle_id: Union[int, float] = raw_data.bundle_id
    provider_id: Union[int, float] = raw_data.provider_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BundleItems)
    query = query.filter(and_(models.BundleItems.id == id))
    bundle_items_edited_record = query.first()

    if bundle_items_edited_record:
        for key, value in {
            "id": id,
            "bundle_id": bundle_id,
            "provider_id": provider_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(bundle_items_edited_record, key, value)

        db.commit()

        db.refresh(bundle_items_edited_record)

        bundle_items_edited_record = (
            bundle_items_edited_record.to_dict()
            if hasattr(bundle_items_edited_record, "to_dict")
            else vars(bundle_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bundle_items_edited_record": bundle_items_edited_record},
    }
    return res


async def delete_bundle_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BundleItems)
    query = query.filter(and_(models.BundleItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bundle_items_deleted = record_to_delete.to_dict()
    else:
        bundle_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bundle_items_deleted": bundle_items_deleted},
    }
    return res


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    user_id: Union[int, float] = raw_data.user_id
    provider_id: Union[int, float] = raw_data.provider_id
    move_id: Union[int, float] = raw_data.move_id
    move_date_dt: str = convert_to_datetime(raw_data.move_date_dt)
    total_amount: float = raw_data.total_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "move_id": move_id,
        "user_id": user_id,
        "provider_id": provider_id,
        "move_date_dt": move_date_dt,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    provider_id: Union[int, float] = raw_data.provider_id
    move_id: Union[int, float] = raw_data.move_id
    move_date_dt: str = convert_to_datetime(raw_data.move_date_dt)
    total_amount: float = raw_data.total_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "move_id": move_id,
            "user_id": user_id,
            "provider_id": provider_id,
            "move_date_dt": move_date_dt,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """24Xb_WIRBy3Ws_3hnZ0heBy3OKCfnFZBnPMq8UtkHds=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    booking_id: Union[int, float] = raw_data.booking_id
    amount: float = raw_data.amount
    payment_method: str = raw_data.payment_method
    transaction_id: str = raw_data.transaction_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "status": status,
        "booking_id": booking_id,
        "created_at_dt": created_at_dt,
        "payment_method": payment_method,
        "transaction_id": transaction_id,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    amount: float = raw_data.amount
    payment_method: str = raw_data.payment_method
    transaction_id: str = raw_data.transaction_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "status": status,
            "booking_id": booking_id,
            "created_at_dt": created_at_dt,
            "payment_method": payment_method,
            "transaction_id": transaction_id,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    provider_id: Union[int, float] = raw_data.provider_id
    booking_id: Union[int, float] = raw_data.booking_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "booking_id": booking_id,
        "provider_id": provider_id,
        "created_at_dt": created_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    provider_id: Union[int, float] = raw_data.provider_id
    booking_id: Union[int, float] = raw_data.booking_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "booking_id": booking_id,
            "provider_id": provider_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def get_user_moves(
    request: Request,
    db: Session,
):

    query = db.query(models.UserMoves)

    user_moves_all = query.all()
    user_moves_all = (
        [new_data.to_dict() for new_data in user_moves_all]
        if user_moves_all
        else user_moves_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_moves_all": user_moves_all},
    }
    return res


async def get_user_moves_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserMoves)
    query = query.filter(and_(models.UserMoves.id == id))

    user_moves_one = query.first()

    user_moves_one = (
        (
            user_moves_one.to_dict()
            if hasattr(user_moves_one, "to_dict")
            else vars(user_moves_one)
        )
        if user_moves_one
        else user_moves_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_moves_one": user_moves_one},
    }
    return res


async def post_user_moves(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserMoves,
):
    user_id: Union[int, float] = raw_data.user_id
    origin_address: str = raw_data.origin_address
    destination_address: str = raw_data.destination_address
    target_move_date_dt: str = convert_to_datetime(raw_data.target_move_date_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "origin_address": origin_address,
        "destination_address": destination_address,
        "target_move_date_dt": target_move_date_dt,
    }
    new_user_moves = models.UserMoves(**record_to_be_added)
    db.add(new_user_moves)
    db.commit()
    db.refresh(new_user_moves)
    user_moves_inserted_record = new_user_moves.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_moves_inserted_record": user_moves_inserted_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_providers(
    request: Request,
    db: Session,
):

    query = db.query(models.Providers)

    providers_all = query.all()
    providers_all = (
        [new_data.to_dict() for new_data in providers_all]
        if providers_all
        else providers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"providers_all": providers_all},
    }
    return res


async def get_providers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Providers)
    query = query.filter(and_(models.Providers.id == id))

    providers_one = query.first()

    providers_one = (
        (
            providers_one.to_dict()
            if hasattr(providers_one, "to_dict")
            else vars(providers_one)
        )
        if providers_one
        else providers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"providers_one": providers_one},
    }
    return res


async def post_providers(
    request: Request,
    db: Session,
    raw_data: schemas.PostProviders,
):
    name: str = raw_data.name
    category_id: Union[int, float] = raw_data.category_id
    rating: float = raw_data.rating
    contact_email: str = raw_data.contact_email
    phone_number: str = raw_data.phone_number
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "rating": rating,
        "category_id": category_id,
        "is_verified": is_verified,
        "phone_number": phone_number,
        "contact_email": contact_email,
        "created_at_dt": created_at_dt,
    }
    new_providers = models.Providers(**record_to_be_added)
    db.add(new_providers)
    db.commit()
    db.refresh(new_providers)
    providers_inserted_record = new_providers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"providers_inserted_record": providers_inserted_record},
    }
    return res


async def put_providers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProvidersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category_id: Union[int, float] = raw_data.category_id
    rating: float = raw_data.rating
    contact_email: str = raw_data.contact_email
    phone_number: str = raw_data.phone_number
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Providers)
    query = query.filter(and_(models.Providers.id == id))
    providers_edited_record = query.first()

    if providers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rating": rating,
            "category_id": category_id,
            "is_verified": is_verified,
            "phone_number": phone_number,
            "contact_email": contact_email,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(providers_edited_record, key, value)

        db.commit()

        db.refresh(providers_edited_record)

        providers_edited_record = (
            providers_edited_record.to_dict()
            if hasattr(providers_edited_record, "to_dict")
            else vars(providers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"providers_edited_record": providers_edited_record},
    }
    return res


async def delete_providers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Providers)
    query = query.filter(and_(models.Providers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        providers_deleted = record_to_delete.to_dict()
    else:
        providers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"providers_deleted": providers_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """24Xb_WIRBy3Ws_3hnZ0heBy3OKCfnFZBnPMq8UtkHds="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_service_bundles(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceBundles)

    service_bundles_all = query.all()
    service_bundles_all = (
        [new_data.to_dict() for new_data in service_bundles_all]
        if service_bundles_all
        else service_bundles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bundles_all": service_bundles_all},
    }
    return res


async def get_service_bundles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceBundles)
    query = query.filter(and_(models.ServiceBundles.id == id))

    service_bundles_one = query.first()

    service_bundles_one = (
        (
            service_bundles_one.to_dict()
            if hasattr(service_bundles_one, "to_dict")
            else vars(service_bundles_one)
        )
        if service_bundles_one
        else service_bundles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bundles_one": service_bundles_one},
    }
    return res


async def post_service_bundles(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceBundles,
):
    bundle_name: str = raw_data.bundle_name
    description: str = raw_data.description
    price: float = raw_data.price
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "price": price,
        "is_active": is_active,
        "bundle_name": bundle_name,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_service_bundles = models.ServiceBundles(**record_to_be_added)
    db.add(new_service_bundles)
    db.commit()
    db.refresh(new_service_bundles)
    service_bundles_inserted_record = new_service_bundles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bundles_inserted_record": service_bundles_inserted_record},
    }
    return res


async def put_service_bundles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceBundlesId,
):
    id: str = raw_data.id
    bundle_name: str = raw_data.bundle_name
    description: str = raw_data.description
    price: float = raw_data.price
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ServiceBundles)
    query = query.filter(and_(models.ServiceBundles.id == id))
    service_bundles_edited_record = query.first()

    if service_bundles_edited_record:
        for key, value in {
            "id": id,
            "price": price,
            "is_active": is_active,
            "bundle_name": bundle_name,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(service_bundles_edited_record, key, value)

        db.commit()

        db.refresh(service_bundles_edited_record)

        service_bundles_edited_record = (
            service_bundles_edited_record.to_dict()
            if hasattr(service_bundles_edited_record, "to_dict")
            else vars(service_bundles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bundles_edited_record": service_bundles_edited_record},
    }
    return res


async def get_service_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceCategories)

    service_categories_all = query.all()
    service_categories_all = (
        [new_data.to_dict() for new_data in service_categories_all]
        if service_categories_all
        else service_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_all": service_categories_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_service_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceCategories)
    query = query.filter(and_(models.ServiceCategories.id == id))

    service_categories_one = query.first()

    service_categories_one = (
        (
            service_categories_one.to_dict()
            if hasattr(service_categories_one, "to_dict")
            else vars(service_categories_one)
        )
        if service_categories_one
        else service_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_one": service_categories_one},
    }
    return res


async def post_service_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceCategories,
):
    category_name: str = raw_data.category_name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon_url": icon_url,
        "description": description,
        "category_name": category_name,
        "created_at_dt": created_at_dt,
    }
    new_service_categories = models.ServiceCategories(**record_to_be_added)
    db.add(new_service_categories)
    db.commit()
    db.refresh(new_service_categories)
    service_categories_inserted_record = new_service_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "service_categories_inserted_record": service_categories_inserted_record
        },
    }
    return res


async def put_service_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceCategoriesId,
):
    id: str = raw_data.id
    category_name: str = raw_data.category_name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ServiceCategories)
    query = query.filter(and_(models.ServiceCategories.id == id))
    service_categories_edited_record = query.first()

    if service_categories_edited_record:
        for key, value in {
            "id": id,
            "icon_url": icon_url,
            "description": description,
            "category_name": category_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(service_categories_edited_record, key, value)

        db.commit()

        db.refresh(service_categories_edited_record)

        service_categories_edited_record = (
            service_categories_edited_record.to_dict()
            if hasattr(service_categories_edited_record, "to_dict")
            else vars(service_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_edited_record": service_categories_edited_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_user_moves_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserMovesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    origin_address: str = raw_data.origin_address
    destination_address: str = raw_data.destination_address
    target_move_date_dt: str = convert_to_datetime(raw_data.target_move_date_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserMoves)
    query = query.filter(and_(models.UserMoves.id == id))
    user_moves_edited_record = query.first()

    if user_moves_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "origin_address": origin_address,
            "destination_address": destination_address,
            "target_move_date_dt": target_move_date_dt,
        }.items():
            setattr(user_moves_edited_record, key, value)

        db.commit()

        db.refresh(user_moves_edited_record)

        user_moves_edited_record = (
            user_moves_edited_record.to_dict()
            if hasattr(user_moves_edited_record, "to_dict")
            else vars(user_moves_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_moves_edited_record": user_moves_edited_record},
    }
    return res


async def delete_user_moves_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserMoves)
    query = query.filter(and_(models.UserMoves.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_moves_deleted = record_to_delete.to_dict()
    else:
        user_moves_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_moves_deleted": user_moves_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """24Xb_WIRBy3Ws_3hnZ0heBy3OKCfnFZBnPMq8UtkHds="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_service_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceCategories)
    query = query.filter(and_(models.ServiceCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_categories_deleted = record_to_delete.to_dict()
    else:
        service_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_categories_deleted": service_categories_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhbnNoaWthLnNocnV0aUBwZXJmb3JhY2FyZS5jb20iLCAidXNlcl9pZCI6ICJkOWM2NWQxZmE0NjM0ZmZlODgxZWE3OGZiNTE3ZjU2YSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBbnNoaWthU2hydXRpIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0MTgwNTM1LCAiZXhwaXJ5X3RpbWUiOiAxNzg0MTgwNTM1ffmIjT2fo6AYepAOGfm2YU_L0l4Lv4I5i2N3NoOodpmZ1pJapAD1M_Yu76Oz0Rap_sziZprv1BypNowERhlNxQ8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e0f1333d686d49adbba6761abf4b32c0",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_service_bundles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceBundles)
    query = query.filter(and_(models.ServiceBundles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_bundles_deleted = record_to_delete.to_dict()
    else:
        service_bundles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bundles_deleted": service_bundles_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
