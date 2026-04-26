from typing import List

from django.shortcuts import get_object_or_404
from ninja import Field, ModelSchema, Query, Router, Schema
from ninja.pagination import paginate
from system.models import Notice
from utils.fu_crud import create, delete, retrieve, update
from utils.fu_ninja import FuFilters, MyPagination
from utils.fu_response import FuResponse
from utils.usual import get_user_info_from_token

router = Router()


class Filters(FuFilters):
    title: str = Field(None, alias="title")
    notice_type: int = Field(None, alias="notice_type")
    is_read: bool = Field(None, alias="is_read")
    user_id: int = Field(None, alias="user_id")


class SchemaIn(ModelSchema):
    user_id: int = Field(None, alias="user")

    class Config:
        model = Notice
        model_exclude = ['id', 'user', 'create_datetime', 'update_datetime']


class SchemaOut(ModelSchema):
    class Config:
        model = Notice
        model_fields = '__all__'


class MarkReadSchema(Schema):
    notice_ids: List[int] = Field(..., alias="notice_ids")


@router.post("/notice", response=SchemaOut)
def create_notice(request, data: SchemaIn):
    notice = create(request, data.dict(), Notice)
    return notice


@router.delete("/notice/{notice_id}")
def delete_notice(request, notice_id: int):
    delete(notice_id, Notice)
    return {"success": True}


@router.put("/notice/{notice_id}", response=SchemaOut)
def update_notice(request, notice_id: int, payload: SchemaIn):
    notice = update(request, notice_id, payload, Notice)
    return notice


@router.get("/notice", response=List[SchemaOut])
@paginate(MyPagination)
def list_notice(request, filters: Filters = Query(...)):
    qs = retrieve(request, Notice, filters)
    return qs


@router.get("/notice/all/list", response=List[SchemaOut])
def all_list_notice(request):
    qs = retrieve(request, Notice)
    return qs


@router.get("/notice/{notice_id}", response=SchemaOut)
def get_notice(request, notice_id: int):
    notice = get_object_or_404(Notice, id=notice_id)
    return notice


@router.get("/notice/my/list", response=List[SchemaOut])
def list_my_notice(request, notice_type: int = None, is_read: bool = None):
    user_info = get_user_info_from_token(request)
    user_id = user_info['id']
    filters = Filters(user_id=user_id)
    if notice_type is not None:
        filters.notice_type = notice_type
    if is_read is not None:
        filters.is_read = is_read
    qs = retrieve(request, Notice, filters)
    return qs


@router.get("/notice/my/unread/count")
def get_my_unread_count(request):
    user_info = get_user_info_from_token(request)
    user_id = user_info['id']
    count = Notice.objects.filter(user_id=user_id, is_read=False).count()
    return {"count": count}


@router.put("/notice/mark/read/{notice_id}")
def mark_read(request, notice_id: int):
    notice = get_object_or_404(Notice, id=notice_id)
    notice.is_read = True
    notice.save()
    return {"success": True}


@router.put("/notice/mark/read/all")
def mark_all_read(request):
    user_info = get_user_info_from_token(request)
    user_id = user_info['id']
    Notice.objects.filter(user_id=user_id, is_read=False).update(is_read=True)
    return {"success": True}


@router.put("/notice/mark/read/batch")
def mark_batch_read(request, data: MarkReadSchema):
    user_info = get_user_info_from_token(request)
    user_id = user_info['id']
    Notice.objects.filter(
        user_id=user_id,
        id__in=data.notice_ids,
        is_read=False
    ).update(is_read=True)
    return {"success": True}
